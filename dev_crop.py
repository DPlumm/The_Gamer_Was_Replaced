from setup import *
from droneUtils import *

def init_crop(x, y, crop, canHarvest, waterLevel, groundType, companion, cost):
	return {
		"Crop": crop,
		"location": (x, y),
		"canHarvest": canHarvest,
		"waterLevel": waterLevel,
		"groundType": groundType,
		"companion": companion,
		"cost": cost,
        "BlockId": -1,
        "CountedLoop": -1,


		# status fields for task system
		"SeenCrop": None,
		"Harvestable": False,
		"NeedsWork": False,
		"NeedKind": "None",
		"LastSeenLoop": -1,
		"LastAction": "None",
		"LastActionLoop": -1,
	}

def newCropAt(x, y, crop):
	return init_crop(x, y, crop, False, 0, Grounds.Grassland, Entities.Grass, {})

# Keep this if other code calls newCrop(), but it should be “locationless”
def newCrop(crop):
	return newCropAt(0, 0, crop)

def cropHere():
	x = get_pos_x()
	y = get_pos_y()
	crop = get_entity_type()
	canHarvest = can_harvest()
	waterLevel = get_water()
	groundType = get_ground_type()
	companion, (_x, _y) = get_companion()
	cost = get_cost()
	return init_crop(x, y, crop, canHarvest, waterLevel, groundType, companion, cost)

def cropAtPos(x, y):
	goTo(x, y)
	return cropHere()
	