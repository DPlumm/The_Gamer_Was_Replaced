from setup import *
from droneUtils import *
from crop import *

global globalMap
	
	
def init_map(worldSize):
	_map = []
	for x in range(worldSize):
		for y in range(worldSize):
			_map.append(init_crop(x, y, Entities.Grass, False, 0, Grounds.Grassland, Entities.Grass, {}))
	return _map
		
def idx(x, y, N):
	return x * N + y

def getCell(_map, x, y):
	return _map[idx(x, y, worldSize)]

def setCell(_map, x, y, cell):
	_map[idx(x, y, worldSize)] = cell


def setStatus(cell, key, value):
	cell[key] = value

def computeNeedKind(seen, target, harvestable):
	# Returns a string describing what needs doing (if anything)
	if seen == None:
		return "Plant"
	if seen == Entities.Dead_Pumpkin:
		return "FixDeadPumpkin"
	if seen != target:
		return "ReplaceWrongCrop"
	if harvestable:
		return "Harvest"
	return "None"

def updateCellStatus(farmMap, x, y, loopCount):
	cell = getCell(farmMap, x, y)

	target = cell["Crop"]
	seen = get_entity_type()
	harv = can_harvest()

	setStatus(cell, "TargetCrop", target)
	setStatus(cell, "SeenCrop", seen)
	setStatus(cell, "Harvestable", harv)
	setStatus(cell, "LastSeenLoop", loopCount)

	needKind = computeNeedKind(seen, target, harv)
	setStatus(cell, "NeedKind", needKind)

	if needKind == "None":
		setStatus(cell, "NeedsWork", False)
	else:
		setStatus(cell, "NeedsWork", True)

	return cell

def mapFromConfig(config):
	N = worldSize

	defaultCrop = Entities.Grass
	if len(config) > 0:
		if config[0]["type"] == "fill":
			defaultCrop = config[0]["crop"]

	# build NxN flat, but with correct (x,y)
	_map = []
	for x in range(N):
		for y in range(N):
			_map.append(newCropAt(x, y, defaultCrop))

	# apply rules
	for rule in config:
		t = rule["type"]
		crop = rule["crop"]

		if t == "fill":
			pass

		elif t == "rect":
			x0 = rule["x"]
			y0 = rule["y"]
			w = rule["w"]
			h = rule["h"]

			if w == 0:
				w = N - x0
			if h == 0:
				h = N - y0

			if x0 < 0:
				x0 = 0
			if y0 < 0:
				y0 = 0

			x1 = x0 + w
			y1 = y0 + h
			if x1 > N:
				x1 = N
			if y1 > N:
				y1 = N

			for xx in range(x0, x1):
				for yy in range(y0, y1):
					setCell(_map, xx, yy, newCropAt(xx, yy, crop))

		elif t == "points":
			for p in rule["points"]:
				xx = p[0]
				yy = p[1]
				if xx >= 0 and xx < N and yy >= 0 and yy < N:
					setCell(_map, xx, yy, newCropAt(xx, yy, crop))

		else:
			print("Unknown config rule type:", t)

	return _map
	
def printMap(_map):
	N = worldSize
	for x in range(N):
		for y in range(N):
			print(x, y, getCell(_map, x, y)["Crop"])
			
def max2(a, b):
	if a > b:
		return a
	return b

def min2(a, b):
	if a < b:
		return a
	return b

def observeCellIntoMap(farmMap, loopCount):
	x = get_pos_x()
	y = get_pos_y()

	cell = getCell(farmMap, x, y)
	cell["SeenCrop"] = get_entity_type()
	cell["Harvestable"] = can_harvest()
	cell["LastSeenLoop"] = loopCount

def pumpkin6x6ReadyAt(farmMap, x, y, loopCount, freshness):
	S = 6
	N = worldSize

	# bounds
	if x < 0 or y < 0 or x >= N or y >= N:
		return False

	# must be a pumpkin TARGET at (x,y)
	if getCell(farmMap, x, y)["Crop"] != Entities.Pumpkin:
		return False

	# candidate top-left anchors for any 6x6 containing (x,y)
	x0_min = max2(0, x - (S - 1))
	y0_min = max2(0, y - (S - 1))
	x0_max = min2(x, N - S)
	y0_max = min2(y, N - S)

	if x0_min > x0_max:
		return False
	if y0_min > y0_max:
		return False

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

					# only consider blocks that are TARGETED as pumpkins
					if cell["Crop"] != Entities.Pumpkin:
						ok = False
						break

					# must be recently observed
					if cell["LastSeenLoop"] < loopCount - freshness:
						ok = False
						break

					# must currently be a harvestable pumpkin (as last observed)
					if cell["SeenCrop"] != Entities.Pumpkin:
						ok = False
						break
					if cell["Harvestable"] != True:
						ok = False
						break

					dy = dy + 1

				if ok != True:
					break

				dx = dx + 1

			if ok == True:
				return True

			y0 = y0 + 1
		x0 = x0 + 1

	return False
	
	
def applyCompanionToMap(farmMap):
	comp = get_companion()
	if comp == None:
		return

	compCrop, (cx, cy) = comp

	# Don’t overwrite pumpkins (keeps the 6x6 rule intact)
	targetThere = getCell(farmMap, cx, cy)["Crop"]
	if targetThere == Entities.Pumpkin:
		return

	# Only override low-priority crops (Grass/Sunflower); adjust to taste
	if targetThere == Entities.Grass or targetThere == Entities.Sunflower:
		setCell(farmMap, cx, cy, newCropAt(cx, cy, compCrop))
		
	
def checkCropInCell(map, x, y):
	return getCell(map, x, y)["Crop"]