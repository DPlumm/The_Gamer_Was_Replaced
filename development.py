from setup import *
from farmingUtils import *
from droneUtils import *
from numberUtils import *
from farmConfig import *
from dev_farmMap import *

global farmMap
global totalPumpkinCount
global grownPumpkinCount

cleanSlate()

grownPumpkinCount = 0
farmMap = mapFromConfig(max_pumpkins)
totalPumpkinCount = prepFieldFromMap(farmMap)

autoFarm(grownPumpkinCount, totalPumpkinCount, farmMap, 500)


