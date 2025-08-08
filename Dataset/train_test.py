import os
import pandas as pd
from PIL import Image
import torch
import torch.nn as nn
from torchvision import models, transforms
from torch.utils.data import Dataset, DataLoader, WeightedRandomSampler
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import multiprocessing

# Windows에서 멀티프로세싱 지원
if __name__ == '__main__':
    multiprocessing.freeze_support()

# 디바이스 설정
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

# 커스텀 데이터셋 클래스
class PersonalColorDataset(Dataset):
    def __init__(self, csv_path, image_dir, transform=None, is_train=False):
        self.data = pd.read_csv(csv_path, sep=',', skipinitialspace=True)
        self.image_dir = image_dir
        self.transform = transform
        self.is_train = is_train
        self.data["label"] = self.data[['fall', 'spring', 'summer', 'winter']].values.argmax(axis=1)
        
        # 데이터셋 정보 출력
        print(f"\n데이터셋 정보:")
        print(f"총 이미지 수: {len(self.data)}")
        print("클래스별 이미지 수:")
        for season in ['fall', 'spring', 'summer', 'winter']:
            count = (self.data[season] == 1).sum()
            print(f"- {season}: {count}개")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        image_path = os.path.join(self.image_dir, row["filename"])
        image = Image.open(image_path).convert('RGB')
        
        if self.transform:
            if self.is_train:
                # 학습 시에는 여러 번의 변환을 적용
                transformed_images = []
                for _ in range(3):  # 각 이미지당 3개의 변형된 버전 생성
                    transformed_images.append(self.transform(image))
                image = torch.stack(transformed_images)
            else:
                image = self.transform(image)
        
        label = int(row["label"])
        return image, label

# 경로 설정
base_dir = "Dataset"
train_csv = os.path.join(base_dir, "train", "_classes.csv")
valid_csv = os.path.join(base_dir, "valid", "_classes.csv")
test_csv = os.path.join(base_dir, "test", "_classes.csv")
train_img_dir = os.path.join(base_dir, "train")
valid_img_dir = os.path.join(base_dir, "valid")
test_img_dir = os.path.join(base_dir, "test")

# 데이터 증강 및 전처리
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
    transforms.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

test_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# 데이터셋 로딩
print("\n데이터셋 로딩 중...")
train_dataset = PersonalColorDataset(train_csv, train_img_dir, train_transform, is_train=True)
valid_dataset = PersonalColorDataset(valid_csv, valid_img_dir, test_transform)
test_dataset = PersonalColorDataset(test_csv, test_img_dir, test_transform)

# 클래스 가중치 계산
def calculate_class_weights(dataset):
    labels = dataset.data["label"].values
    class_counts = np.bincount(labels)
    total_samples = len(labels)
    class_weights = total_samples / (len(class_counts) * class_counts)
    return torch.FloatTensor(class_weights)

# 가중치 샘플러 생성
class_weights = calculate_class_weights(train_dataset)
weighted_sampler = WeightedRandomSampler(
    weights=class_weights[train_dataset.data["label"].values],
    num_samples=len(train_dataset),
    replacement=True
)

# 데이터로더 생성
train_loader = DataLoader(
    train_dataset, 
    batch_size=16,
    sampler=weighted_sampler,
    num_workers=0  # 멀티프로세싱 비활성화
)
valid_loader = DataLoader(valid_dataset, batch_size=16, shuffle=False, num_workers=0)
test_loader = DataLoader(test_dataset, batch_size=16, shuffle=False, num_workers=0)

# 모델 정의
print("\n모델 초기화 중...")
model = models.resnet18(pretrained=True)
model.fc = nn.Linear(model.fc.in_features, 4)
model = model.to(device)

# 손실함수 및 옵티마이저
criterion = nn.CrossEntropyLoss(weight=class_weights.to(device))
optimizer = torch.optim.AdamW(model.parameters(), lr=0.0001, weight_decay=0.01)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, 'max', patience=3, factor=0.5)

# 학습 함수
def train_epoch(model, loader, criterion, optimizer, device):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    for images, labels in loader:
        if isinstance(images, list):
            images = images[0]  # 첫 번째 변형된 이미지만 사용
        images, labels = images.to(device), labels.to(device)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()
    
    epoch_loss = running_loss / len(loader)
    epoch_acc = correct / total
    return epoch_loss, epoch_acc

# 검증 함수
def validate(model, loader, criterion, device):
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    all_preds = []
    all_labels = []
    
    with torch.no_grad():
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            _, predicted = outputs.max(1)
            total += labels.size(0)
            correct += predicted.eq(labels).sum().item()
            
            all_preds.extend(predicted.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
    
    epoch_loss = running_loss / len(loader)
    epoch_acc = correct / total
    return epoch_loss, epoch_acc, all_preds, all_labels

# 학습 루프
print("\n학습 시작...")
num_epochs = 15  # 에폭 수 증가
best_acc = 0
train_losses, train_accs = [], []
val_losses, val_accs = [], []

for epoch in range(num_epochs):
    # 학습
    train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, device)
    train_losses.append(train_loss)
    train_accs.append(train_acc)
    
    # 검증
    val_loss, val_acc, _, _ = validate(model, valid_loader, criterion, device)
    val_losses.append(val_loss)
    val_accs.append(val_acc)
    
    # 학습률 조정
    scheduler.step(val_acc)
    
    print(f"\nEpoch [{epoch+1}/{num_epochs}]")
    print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}")
    print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")
    
    # 최고 성능 모델 저장
    if val_acc > best_acc:
        best_acc = val_acc
        torch.save(model.state_dict(), "best_model.pth")
        print(f"New best model saved! (Accuracy: {best_acc:.4f})")

# 학습 과정 시각화
plt.figure(figsize=(12, 4))

plt.subplot(1, 2, 1)
plt.plot(train_losses, label='Train Loss')
plt.plot(val_losses, label='Validation Loss')
plt.title('Loss Curves')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(train_accs, label='Train Accuracy')
plt.plot(val_accs, label='Validation Accuracy')
plt.title('Accuracy Curves')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.legend()

plt.tight_layout()
plt.savefig('training_curves.png')
plt.close()

# 테스트셋 평가
print("\n테스트셋 평가 중...")
model.load_state_dict(torch.load("best_model.pth"))
test_loss, test_acc, test_preds, test_labels = validate(model, test_loader, criterion, device)

# 분류 보고서 출력
class_names = ['fall', 'spring', 'summer', 'winter']
print("\n분류 성능 보고서:")
print(classification_report(test_labels, test_preds, target_names=class_names))

# 혼동 행렬 시각화
cm = confusion_matrix(test_labels, test_preds)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=class_names,
            yticklabels=class_names)
plt.title('Confusion Matrix')
plt.xlabel('Predicted')
plt.ylabel('True')
plt.tight_layout()
plt.savefig('confusion_matrix.png')
plt.close()

print(f"\n테스트 정확도: {test_acc:.4f}")
print("학습 및 평가 완료!")

def analyze_personal_color(image_path):
    # 모델 로드
    model = models.resnet18(pretrained=True)
    model.fc = nn.Linear(model.fc.in_features, 4)
    model.load_state_dict(torch.load('best_model.pth', map_location=device))
    model.eval()

    # 이미지 전처리
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
    ])

    try:
        # 이미지 처리
        image = Image.open(image_path).convert('RGB')
        image_tensor = transform(image).unsqueeze(0)
        
        # 예측
        with torch.no_grad():
            outputs = model(image_tensor)
            _, predicted = torch.max(outputs, 1)
            
        # 결과 매핑
        seasons = ['fall', 'spring', 'summer', 'winter']
        result = seasons[predicted.item()]
        
        return f'당신의 퍼스널 컬러는 {result}입니다.'
        
    except Exception as e:
        return f'오류가 발생했습니다: {str(e)}'

if __name__ == '__main__':
    # 테스트할 이미지 경로
    image_path = 'test_image.jpg'  # 분석할 이미지 경로를 여기에 입력하세요
    result = analyze_personal_color(image_path)
    print(result)
