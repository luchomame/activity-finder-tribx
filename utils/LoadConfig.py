   
import configparser 

class LoadConfig:
    def __init__(self,ini="config.ini",section='DEFAULT'):
        self.config=configparser.ConfigParser(interpolation=configparser.ExtendedInterpolation())
        self.section=section
        self.config.read(ini)
        
    
    def get_config_var(self,var_name=None,section='DEFAULT'):
        return self.config[section][var_name]
