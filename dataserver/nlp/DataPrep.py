import pandas as pd
import string
from dataserver.datastore.Color import Color
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from transformers import BertTokenizer, BertModel
import torch
from dataserver.datastore.Decorators import record_time
from tqdm import tqdm



def save_tensor(tensor, file_path):
    torch.save(tensor, file_path)
    print(f"Tensor saved to {file_path}")

def load_tensor(file_path):
    tensor = torch.load(file_path)
    print(f"Tensor loaded from {file_path}")
    return tensor


class DataPrep:
    
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = None
        self._processed_data = None
        ## Get all stop words
        self.stop_words = set(stopwords.words('english'))
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.model = BertModel.from_pretrained('bert-base-uncased')

    def load_data(self, columns=[]):
        try:
            self.data = pd.read_csv(self.file_path, usecols=columns)
            print(Color.blue(f"Loaded columns: {columns}"))
        except Exception as e:
            print(f"Error load_data: {e}")
            
    def preprocess(self,text):
            
            if pd.isnull(text):
                return text 
            
            # Lowercase
            text = text.lower() 
            # remove punctuation
            text = text.translate(str.maketrans('', '', string.punctuation))
            
            # tokenize to remove stop words 
            tokens = word_tokenize(text)
            # removal from stopwords  
            filtered_tokens = [word for word in tokens if word not in self.stop_words]
            # Join back 
            input_txt=' '.join(filtered_tokens)
            
            return input_txt

    

    def preprocess_columns(self, columns= { }):       
        for src,target in columns.items():
           self.data[target] = self.data[src].apply(self.preprocess)
           print(Color.blue(f"Preprocessed column: {src} and created {target}"))
       
    
    def create_multi_hot_encoding(self,keep_columns=[],pivot_columns=[],label_prefix="label_"):
        value_name="_labels_"
        df = self.data[keep_columns]        
        df=pd.melt(df,id_vars=pivot_columns,value_name=value_name,var_name="drop_me")
        df = df.drop("drop_me", axis=1)
        df = df.dropna(subset=[value_name])
        df = df[df[value_name].str.strip() != ""]
        df = df[df[value_name] != None]
        df = pd.get_dummies(df, columns=[value_name], prefix=label_prefix, prefix_sep="")
        # df = df.drop(label_prefix, axis=1) 
        df = df.groupby(pivot_columns).sum().astype(bool).astype(float).reset_index()
        self._processed_data=df 
        
    @property
    def processed_data(self):
        return self._processed_data
        
    
    def get_ground_truth_vector(self,prefix='label_'):
        label_columns = self.processed_data.filter(like=prefix).columns
        label_vector = torch.tensor(self.processed_data[label_columns].values, dtype=torch.float32)
        # return label_vector, label_columns
        # label_vector = self.processed_data[label_columns].apply(lambda row: np.array(row), axis=1)
        return label_vector,label_columns.tolist()
    
    @record_time
    def get_all_embeddings(self,text_list=[],batch_size=1000):
        ctr=0
        all_embeddings=[]
        for i in tqdm(range(0, len(text_list), batch_size),desc="Generating input vector from text"):
            batch = text_list[i:i + batch_size]  # Get the current batch
            ctr=ctr+1
            print(f"Processing batch {ctr}, items {i} to {i + batch_size - 1} - Type {type(batch)}")
            encoding = self.tokenizer(batch.tolist(),padding=True,truncation=True,max_length=512,return_tensors='pt', add_special_tokens=True)
            input_ids = encoding['input_ids']  # Token IDs
            attention_mask = encoding['attention_mask']  # Attention mask
            #print(f"Attention mask: {attention_mask.shape}")
            #print(f"InputIds: {input_ids.shape}")
            with torch.no_grad():
                outputs = self.model(input_ids, attention_mask=attention_mask)
                word_embeddings = outputs.last_hidden_state[:,0,:]  # This contains the embeddings
                all_embeddings.append(word_embeddings)
                #print(f"word_embeddings: {word_embeddings.shape}")
        
        ## vertical joining so dimension zero 
        embeddings_tensor = torch.cat(all_embeddings,dim=0)
        print("Final input vector " , embeddings_tensor.shape) 
        return embeddings_tensor   
    

