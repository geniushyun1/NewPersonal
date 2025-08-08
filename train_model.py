import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
import matplotlib.pyplot as plt

# Dataset 클래스 구현
class PersonalColorDataset(Dataset):
    def __init__(self, csv_path, image_dir, transform=None):
        self.data = pd.read_csv(csv_path, sep=',', skipinitialspace=True)
        self.image_dir = image_dir
        self.transform = transform
        self.data["label"] = self.data[['fall', 'spring', 'summer', 'winter']].values.argmax(axis=1)
        
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        image_path = os.path.join(self.image_dir, row["filename"])
        image = Image.open(image_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
        
        label = int(row["label"])
        return image, label

def train_model():
    # 데이터 전처리
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    # 데이터 준비
    base_dir = "Dataset"
    train_csv = os.path.join(base_dir, "train", "_classes.csv")
    valid_csv = os.path.join(base_dir, "valid", "_classes.csv")
    train_img_dir = os.path.join(base_dir, "train")
    valid_img_dir = os.path.join(base_dir, "valid")
    
    train_dataset = PersonalColorDataset(train_csv, train_img_dir, transform=transform)
    valid_dataset = PersonalColorDataset(valid_csv, valid_img_dir, transform=transform)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    valid_loader = DataLoader(valid_dataset, batch_size=32, shuffle=False)

    # 모델 구성
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = models.resnet18(pretrained=True)
    model.fc = nn.Linear(model.fc.in_features, 4)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    # 학습 루프
    num_epochs = 5
    best_train_acc = 0.0

    for epoch in range(num_epochs):
        model.train()
        correct_train = 0
        total_train = 0
        
        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            _, predicted = torch.max(outputs.data, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()
        
        train_acc = 100 * correct_train / total_train
        
        # Validation
        model.eval()
        correct_valid = 0
        total_valid = 0
        
        with torch.no_grad():
            for images, labels in valid_loader:
                images = images.to(device)
                labels = labels.to(device)
                
                outputs = model(images)
                _, predicted = torch.max(outputs.data, 1)
                total_valid += labels.size(0)
                correct_valid += (predicted == labels).sum().item()
        
        valid_acc = 100 * correct_valid / total_valid
        
        print(f"Epoch [{epoch+1}/{num_epochs}] | Train Acc: {train_acc:.2f}% | Valid Acc: {valid_acc:.2f}%")
        
        # 최고 train accuracy 모델 저장
        if train_acc > best_train_acc:
            best_train_acc = train_acc
            torch.save(model.state_dict(), 'personal_color_model.pth')
            print(f"모델 저장됨 (Train Accuracy: {train_acc:.2f}%)")

if __name__ == '__main__':
    train_model() 