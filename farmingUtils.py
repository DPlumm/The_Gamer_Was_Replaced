from setup import *
from plantingUtils import *
from droneUtils import *
from numberUtils import *
from farmMap import *
from crop import *

def prepField():
	for i in range(3):
		for i in range(worldSize):
			plantCarrot()
			move(North)
		move(East)
	for i in range(1):
		for i in range(worldSize):
			plantBush()
			move(North)
		move(East)
	for i in range(1):
		for i in range(worldSize):
			plantGrass()
			move(North)
		move(East)
	for i in range(worldSize):
		if (get_pos_y() % 2 == 0):
			plantTree()
		move(North)
	move(East)
	for i in range(worldSize):
		if (get_pos_y() % 2 != 0):
			plantTree()
		move(North)
	move(East)
	for i in range(worldSize):
		if (get_pos_y() % 2 == 0):
			plantTree()
		move(North)
	move(East)
	for i in range(1):
		for i in range(worldSize):
			plantGrass()
			move(North)
		move(East)
	for i in range(1):
		for i in range(worldSize):
			plantBush()
			move(North)
		move(East)
	for i in range(6):
		for i in range(worldSize):
			plantPumpkin()
			pumpkinCount = pumpkinCount + 1
			move(North)
		move(East)
	goHome()

	return pumpkinCount

def prepFieldFromMap(_map):
	N = worldSize
	pumpkinCount = 0
	goHome()

	# Track where we think we are (assumes goHome() -> (0,0))
	xPos = 0
	yPos = 0

	goingUp = True
	for x in range(N):
		for step in range(N):
			if goingUp:
				y = step
			else:
				y = N - 1 - step

			crop = getCell(_map, x, y)["Crop"]
			prepAndPlant(crop)

			if crop == Entities.Pumpkin:
				pumpkinCount = pumpkinCount + 1

			# move within column without wrapping
			if step != N - 1:
				if goingUp:
					(xPos, yPos) = safeMove(North, xPos, yPos, N)
				else:
					(xPos, yPos) = safeMove(South, xPos, yPos, N)

		# move to next column without wrapping
		if x != N - 1:
			(xPos, yPos) = safeMove(East, xPos, yPos, N)
			if goingUp:
				goingUp = False
			else:
				goingUp = True

	goHome()
	return pumpkinCount
	
	
	
def prepFieldFromConfig(config):
	pumpkinCount = 0
	goHome()
	for entry in config:
		height, width = entry["size"]
		crop = entry["crop"]
		if width == 0:
			for i in range(worldSize):
				for i in range(worldSize):
					prepAndPlant(crop)
					if crop == Entities.Pumpkin:
						pumpkinCount += 1
					move(North)
				move(East)
		else:
			for i in range(width):
				if height == 0:
					for i in range(worldSize):
						prepAndPlant(crop)
						if crop == Entities.Pumpkin:
							pumpkinCount += 1
						move(North)
				else:
					for i in range(height):
						prepAndPlant(crop)
						if crop == Entities.Pumpkin:
							pumpkinCount += 1
						move(North)
				move(East)
	return pumpkinCount
		
def prepPumpkinField():
	worldSize = get_world_size()
	for i in range(worldSize):
		for i in range(worldSize):
			plantPumpkin()
			move(North)
		move(East)
	return worldSize
	
def pumpkinFarm(loop):
	worldSize = prepPumpkinField()
	totalCount = worldSize * worldSize
	harvestCount = 0

	while harvestCount < loop:
		grownCount = 0
		for i in range(worldSize):
			for i in range(worldSize):
				if get_entity_type() == Entities.Pumpkin and can_harvest():
					move(North)
					grownCount = grownCount + 1
				else:
					harvest()
					plant(Entities.Pumpkin)
					move(North)
			move(East)
			if grownCount == totalCount:
				harvest()
				harvestCount = harvestCount + 1
	
			
		
def autoFarm(grownPumpkinCount, totalPumpkinCount, farmMap, limit):
	loopCount = 0
	n = 1
	if (limit == 0): 
		n = 0
	while loopCount <= limit:
		loopCount = loopCount + n
		goHome()
		print(ordinal(loopCount), " Loop")
		
		goingUp = True
		for x in range(worldSize):
			for step in range(worldSize):
				if goingUp:
					y = step
				else:
					y = worldSize - 1 - step

				cell = getCell(farmMap, x, y)
				target = cell["Crop"]

				# --- status BEFORE acting
				updateCellStatus(farmMap, x, y, loopCount)
				cell = getCell(farmMap, x, y)  # re-fetch in case dict refs are quirky
				seenBefore = cell["SeenCrop"]
				needBefore = cell["NeedKind"]
				cell["SeenCropBefore"] = seenBefore
				cell["NeedKindBefore"] = needBefore

				# --- act
				grownPumpkinCount = harvestAndRePlant(grownPumpkinCount, totalPumpkinCount, target)

				# --- status AFTER acting
				updateCellStatus(farmMap, x, y, loopCount)
				cell = getCell(farmMap, x, y)
				seenAfter = cell["SeenCrop"]
				needAfter = cell["NeedKind"]
				cell["SeenCropAfter"] = seenAfter
				cell["NeedKindAfter"] = needAfter

				# Infer what we just did and audit
				action = "None"
				if seenBefore == None and seenAfter == target:
					action = "Planted"
				elif seenBefore == Entities.Dead_Pumpkin and seenAfter == Entities.Pumpkin:
					action = "FixedDeadPumpkin"
				elif seenBefore != target and seenAfter == target:
					action = "ReplacedCrop"
				elif needBefore == "Harvest" and seenAfter == target:
					action = "HarvestedAndReplanted"
				cell["LastAction"] = action
				cell["LastActionLoop"] = loopCount

				# move within column
				if step != worldSize - 1:
					if goingUp:
						move(North)
					else:
						move(South)

			# move to next column
			if x != worldSize - 1:
				move(East)
				if goingUp:
					goingUp = False
				else:
					goingUp = True
		
def harvestAndRePlant(grownPumpkinCount, totalPumpkinCount, targetCrop):
	current = get_entity_type()

	if get_water() < 0.3:
		use_item(Items.Water)

	# If the tile is empty (common after mega pumpkin harvest), replant what the map expects
	if current == None:
		plant(targetCrop)
		return grownPumpkinCount

	# Fix dead pumpkin immediately
	if current == Entities.Dead_Pumpkin:
		harvest()
		plant(Entities.Pumpkin)
		return grownPumpkinCount

	# If something else is here (wrong crop), replace it if possible
	if current != targetCrop:
		if can_harvest():
			harvest()
			plant(targetCrop)
		return grownPumpkinCount

	# Now current == targetCrop
	if targetCrop == Entities.Pumpkin:
		if can_harvest():
			grownPumpkinCount = grownPumpkinCount + 1
			if grownPumpkinCount == totalPumpkinCount:
				harvest()
				plant(Entities.Pumpkin)   # replant the tile you harvested on
				grownPumpkinCount = 0
		return grownPumpkinCount

	# Non-pumpkins: harvest and replant when ready
	if can_harvest():
		harvest()
		plant(targetCrop)

	return grownPumpkinCount
	