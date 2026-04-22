#from . import users, roles, organizations
#from models.inventory import Assets,Desktop,Keyboard,Laptop,LaptopCharger,LaptopStand,License,Monitor,Mouse,NetworkCables,NetworkSwitch,Os,Router,Printer,Server,Wifi,AssetManagement
# from models.base import Base
# import models   

# target_metadata = Base.metadata
from .users import *
from .roles import *
from .organizations import *
#from .inventory import *
from .inventory import Assets,Desktop,Keyboard,Laptop,LaptopCharger,LaptopStand,License,Monitor,Mouse,NetworkCables,NetworkSwitch,Os,Router,Printer,Server,Wifi,AssetManagement