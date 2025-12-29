from setup import *
from dev_plantingUtils import *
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
	
from setup import *
from droneUtils import *
from crop import *

S = 6  # pumpkin block size


def max2(a, b):
	if a > b:
		return a
	return b

def min2(a, b):
	if a < b:
		return a
	return b


def observeIntoMap(farmMap, x, y, loopIndex):
	cell = getCell(farmMap, x, y)
	cell["SeenCrop"] = get_entity_type()
	cell["Harvestable"] = can_harvest()
	cell["LastSeenLoop"] = loopIndex
	return cell


def assumePlanted(farmMap, x, y, crop, loopIndex):
	cell = getCell(farmMap, x, y)
	cell["SeenCrop"] = crop
	cell["Harvestable"] = False
	cell["LastSeenLoop"] = loopIndex


def isPumpkinCellReady(cell, loopIndex, freshness):
	# Must be a target pumpkin tile, recently observed, and observed as harvestable pumpkin.
	if cell["Crop"] != Entities.Pumpkin:
		return False
	if cell["LastSeenLoop"] < loopIndex - freshness:
		return False
	if cell["SeenCrop"] != Entities.Pumpkin:
		return False
	if cell["Harvestable"] != True:
		return False
	return True


def findReadyPumpkinBlockContaining(farmMap, x, y, loopIndex, freshness):
	N = worldSize

	# Only consider blocks if the TARGET is pumpkin at (x,y)
	if getCell(farmMap, x, y)["Crop"] != Entities.Pumpkin:
		return None

	x0_min = max2(0, x - (S - 1))
	y0_min = max2(0, y - (S - 1))
	x0_max = min2(x, N - S)
	y0_max = min2(y, N - S)

	if x0_min > x0_max:
		return None
	if y0_min > y0_max:
		return None

	x0 = x0_min
	while x0 <= x0_max:
		y0 = y0_min
		while y0 <= y0_max:
			ok = True

			dx = 0
			while dx < S:
				dy = 0
				while dy < S:
					cx = x0 + dx
					cy = y0 + dy
					cell = getCell(farmMap, cx, cy)

					if isPumpkinCellReady(cell, loopIndex, freshness) != True:
						ok = False
						break

					dy = dy + 1

				if ok != True:
					break
				dx = dx + 1

			if ok == True:
				return (x0, y0)

			y0 = y0 + 1
		x0 = x0 + 1

	return None


def markPumpkinBlockHarvestedInMap(farmMap, x0, y0, loopIndex):
	# After mega-harvest, the whole 6x6 area becomes empty.
	# Mark it empty in the map so readiness checks won’t trigger again in this pass.
	dx = 0
	while dx < S:
		dy = 0
		while dy < S:
			cx = x0 + dx
			cy = y0 + dy
			cell = getCell(farmMap, cx, cy)
			cell["SeenCrop"] = None
			cell["Harvestable"] = False
			cell["LastSeenLoop"] = loopIndex
			dy = dy + 1
		dx = dx + 1

from setup import *
from droneUtils import *
from dev_farmMap import *  # for getCell / setCell / worldSize

S = 6

def initPumpkinBlocks(farmMap):
	N = worldSize
	blocks = []

	# Ensure keys exist
	for x in range(N):
		for y in range(N):
			cell = getCell(farmMap, x, y)
			cell["BlockId"] = -1
			cell["CountedLoop"] = -1

	# Find every 6x6 target-pumpkin block and label its cells with BlockId
	for x0 in range(N - S + 1):
		for y0 in range(N - S + 1):
			cell0 = getCell(farmMap, x0, y0)

			# top-left must be pumpkin target and unassigned
			if cell0["Crop"] != Entities.Pumpkin:
				continue
			if cell0["BlockId"] != -1:
				continue

			ok = True
			for dx in range(S):
				for dy in range(S):
					if getCell(farmMap, x0 + dx, y0 + dy)["Crop"] != Entities.Pumpkin:
						ok = False
						break
				if ok != True:
					break

			if ok == True:
				block = {"x0": x0, "y0": y0, "count": 0, "loop": -1}
				blocks.append(block)
				bid = len(blocks) - 1

				for dx in range(S):
					for dy in range(S):
						c = getCell(farmMap, x0 + dx, y0 + dy)
						c["BlockId"] = bid

	return blocks


def invalidateBlockInMap(farmMap, block, loopIndex):
	x0 = block["x0"]
	y0 = block["y0"]

	for dx in range(S):
		for dy in range(S):
			cx = x0 + dx
			cy = y0 + dy
			cell = getCell(farmMap, cx, cy)
			cell["SeenCrop"] = None
			cell["Harvestable"] = False
			cell["LastSeenLoop"] = loopIndex
			cell["CountedLoop"] = -1


def harvestAndRePlant_BlockCount(farmMap, blocks, loopIndex):
	x = get_pos_x()
	y = get_pos_y()

	cell = getCell(farmMap, x, y)
	targetCrop = cell["Crop"]

	seen = get_entity_type()
	harv = can_harvest()

	# Update map observation
	cell["SeenCrop"] = seen
	cell["Harvestable"] = harv
	cell["LastSeenLoop"] = loopIndex

	if get_water() < 0.3:
		use_item(Items.Water)

	# Empty (common after mega harvest)
	if seen == None:
		plant(targetCrop)
		cell["SeenCrop"] = targetCrop
		cell["Harvestable"] = False
		return

	# Dead pumpkin
	if seen == Entities.Dead_Pumpkin:
		harvest()
		plant(Entities.Pumpkin)
		cell["SeenCrop"] = Entities.Pumpkin
		cell["Harvestable"] = False
		return

	# Wrong crop
	if seen != targetCrop:
		if harv == True:
			harvest()
			plant(targetCrop)
			cell["SeenCrop"] = targetCrop
			cell["Harvestable"] = False
		return

	# Correct crop
	if targetCrop == Entities.Pumpkin:
		if harv == True:
			bid = cell["BlockId"]
			if bid != -1:
				block = blocks[bid]

				# Reset block counter at start of each loop
				if block["loop"] != loopIndex:
					block["loop"] = loopIndex
					block["count"] = 0

				# Count each tile once per loop
				if cell["CountedLoop"] != loopIndex:
					cell["CountedLoop"] = loopIndex
					block["count"] = block["count"] + 1

				# When all 36 tiles have been seen harvestable this loop, mega harvest now
				if block["count"] >= 36:
					harvest()

					# Immediately invalidate whole block in the MAP to avoid repeated harvesting this pass
					invalidateBlockInMap(farmMap, block, loopIndex)

					# Start replanting on the current tile
					plant(Entities.Pumpkin)
					cell["SeenCrop"] = Entities.Pumpkin
					cell["Harvestable"] = False

					# Reset count (next loop will recount)
					block["count"] = 0
		return

	# Non-pumpkins
	if harv == True:
		harvest()
		plant(targetCrop)
		cell["SeenCrop"] = targetCrop
		cell["Harvestable"] = False

		
def autoFarm(grownPumpkinCount, totalPumpkinCount, farmMap, loopTarget):
	blocks = initPumpkinBlocks(farmMap)

	loopIndex = 0
	while loopIndex < loopTarget:
		goHome()
		loopIndex = loopIndex + 1
		print(ordinal(loopIndex), " Loop")
		
		goingUp = True
		for x in range(worldSize):
			for step in range(worldSize):
				harvestAndRePlant_BlockCount(farmMap, blocks, loopIndex)

				if step != worldSize - 1:
					if goingUp:
						move(North)
					else:
						move(South)

			if x != worldSize - 1:
				move(East)
				if goingUp:
					goingUp = False
				else:
					goingUp = True

		



def harvestAndRePlant_MapDriven(farmMap, loopIndex, freshness):
	x = get_pos_x()
	y = get_pos_y()

	cell = observeIntoMap(farmMap, x, y, loopIndex)

	targetCrop = cell["Crop"]
	current = cell["SeenCrop"]
	harv = cell["Harvestable"]

	if get_water() < 0.3:
		use_item(Items.Water)

	# Empty (often after mega harvest)
	if current == None:
		plant(targetCrop)
		assumePlanted(farmMap, x, y, targetCrop, loopIndex)
		return

	# Dead pumpkin
	if current == Entities.Dead_Pumpkin:
		harvest()
		plant(Entities.Pumpkin)
		assumePlanted(farmMap, x, y, Entities.Pumpkin, loopIndex)
		return

	# Wrong crop
	if current != targetCrop:
		if harv == True:
			harvest()
			plant(targetCrop)
			assumePlanted(farmMap, x, y, targetCrop, loopIndex)
		return

	# current == targetCrop
	if targetCrop == Entities.Pumpkin:
		if harv == True:
			anchor = findReadyPumpkinBlockContaining(farmMap, x, y, loopIndex, freshness)
			if anchor != None:
				x0, y0 = anchor

				# Mega harvest once per ready block
				harvest()

				# Invalidate the whole block in the map immediately (prevents repeat harvest in same pass)
				markPumpkinBlockHarvestedInMap(farmMap, x0, y0, loopIndex)

				# Start replanting immediately at current tile
				plant(Entities.Pumpkin)
				assumePlanted(farmMap, x, y, Entities.Pumpkin, loopIndex)
		return

	# Non-pumpkins: harvest + replant when ready
	if harv == True:
		harvest()
		plant(targetCrop)
		assumePlanted(farmMap, x, y, targetCrop, loopIndex)

		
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
	
def harvestAndRePlantMega(farmMap, loopCount):
	# record observation BEFORE acting
	observeCellIntoMap(farmMap, loopCount)

	x = get_pos_x()
	y = get_pos_y()
	targetCrop = getCell(farmMap, x, y)["Crop"]
	current = get_entity_type()

	if get_water() < 0.3:
		use_item(Items.Water)

	if current == None:
		plant(targetCrop)

	elif current == Entities.Dead_Pumpkin:
		harvest()
		plant(Entities.Pumpkin)

	elif current != targetCrop:
		if can_harvest():
			harvest()
			plant(targetCrop)

	else:
		# current == targetCrop
		if targetCrop == Entities.Pumpkin:
			if can_harvest():
				# Only harvest when a full 6x6 is ready
				if pumpkin6x6ReadyAt(farmMap, x, y, loopCount, 0):
					harvest()
					plant(Entities.Pumpkin)
		else:
			if can_harvest():
				harvest()
				plant(targetCrop)

	# record observation AFTER acting (so the map reflects harvest/plant)
	observeCellIntoMap(farmMap, loopCount)
	
	