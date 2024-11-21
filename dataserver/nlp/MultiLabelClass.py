import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim


import torch
from torch.utils.data import TensorDataset, random_split

def split_dataset(inputs, labels, train_ratio=0.8):
    
    # This would make it like : ((input1, label1), (input2, label2), (input3, label3))
    dataset = TensorDataset(inputs, labels)
    
    
    # Define split sizes
    train_size = int(train_ratio * len(dataset))
    test_size = len(dataset) - train_size

    train_dataset, test_dataset = random_split(dataset, [train_size, test_size])

    # Splits into input and label tupules 
    # (input1,input2,input3) (label1,label2,label3)
    train_inputs, train_labels = zip(*train_dataset)
    test_inputs, test_labels = zip(*test_dataset)

    # Convert them back to tensors. 
    train_inputs = torch.stack(train_inputs,dim=0)
    train_labels = torch.stack(train_labels,dim=0)
    test_inputs = torch.stack(test_inputs,dim=0)
    test_labels = torch.stack(test_labels,dim=0)

    return train_inputs, train_labels, test_inputs, test_labels



## REference 
class MultiLabelClass(nn.Module):
    
    def __init__(self,input_size=768,hidden_size=(),output_size=33):
        super().__init__() ## Calling helps you get more features from the basse class
        self.input_layer=nn.Linear(input_size,512)
        self.hidden_layer=nn.Linear(512,256)
        self.hidden_layer_1=nn.Linear(256,128)
        self.output=nn.Linear(128,output_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(p=0.3) 
        self.sigmoid = nn.Sigmoid()
        
        
    def forward(self, x):
        x = self.relu(self.input_layer(x))
        x = self.dropout(x) 
        x = self.relu(self.hidden_layer(x))
        x = self.dropout(x) 
        x = self.relu(self.hidden_layer_1(x))
        x = self.dropout(x) 
        x = self.sigmoid(self.output(x))
        return x
        
