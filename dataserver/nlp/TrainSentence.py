from nltk.corpus import stopwords
import nltk 
from gensim.models import Word2Vec
#from nltk.stem import WordNetLemmatizer
from gensim.models.word2vec import Text8Corpus

# Generator to feed into word to vector. 
class TrainSentences(object):
    def __init__(self, dirname,remove_stop_words):
        self.dirname = dirname
        self.remove_stop_words=remove_stop_words
        self.stop_words=stopwords.words('english')
        #self.lemmatizer = WordNetLemmatizer()
         
 
    def __iter__(self):
        for fname in os.listdir(self.dirname):
            # print("processing :: ",fname)
            ful_f = os.path.join(self.dirname, fname)
            if fname == "text8":
                corpus = Text8Corpus(ful_f)
                for doc in corpus:
                    word_tokens=[word for word in doc if not word in self.stop_words]
                    yield word_tokens
                        
            else:
                x = readCSV(ful_f)
                for word_tokens in x:
                    word_tokens=[word for word in word_tokens if not word in self.stop_words]
                    yield word_tokens