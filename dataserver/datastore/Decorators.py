import time 
from dataserver.datastore.Color import Color

# python executes wrapper function returned from decorator function call
def record_time(func):
    def mywrapper(*args,**kwargs):
        start_time=time.time()
        res = func(*args,**kwargs)
        end_time=time.time() 
        print(Color.yellow(f"Function '{func.__name__}' took {end_time - start_time:.4f} seconds to execute."))
        return res 
    
    return mywrapper  
        
