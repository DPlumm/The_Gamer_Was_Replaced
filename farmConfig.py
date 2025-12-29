# dev_farmConfig.py
# Rules implemented:
# - Pumpkins only ever appear inside full 6x6 blocks.
# - Every template includes sunflowers.
# - Companion-aware planting is handled at runtime

from setup import *

S = 6  # pumpkin block size

def cfgFill(crop):
	return {"type": "fill", "crop": crop}

def cfgRect(crop, x, y, w, h):
	# NOTE: In your mapFromConfig, w==0 and h==0 mean "to edge".
	return {"type": "rect", "crop": crop, "x": x, "y": y, "w": w, "h": h}

def cfgPoints(crop, points):
	return {"type": "points", "crop": crop, "points": points}

def appendStripe(cfg, crop, x, w):
	# vertical stripe, full height
	if w > 0:
		cfg.append(cfgRect(crop, x, 0, w, 0))

GAP = 1   # distance between 6x6 blocks (1 tile of separator crop)
S = 6     # block size

def addPumpkinBlocks(cfg, x0, y0, w, h, sepCrop):
	N = worldSize

	if w == 0:
		w = N - x0
	if h == 0:
		h = N - y0

	# Fill the entire pumpkin zone with separator crop first (sunflowers recommended)
	cfg.append(cfgRect(sepCrop, x0, y0, w, h))

	xMax = x0 + w
	yMax = y0 + h

	step = S + GAP

	xx = x0
	while xx + S <= xMax:
		yy = y0
		while yy + S <= yMax:
			cfg.append(cfgRect(Entities.Pumpkin, xx, yy, S, S))
			yy = yy + step
		xx = xx + step
		

def halfFloor(n):
	h = 0
	while n >= 2:
		n = n - 2
		h = h + 1
	return h


# -------- Template 1: Balanced vertical bands (trees checkerboard, pumpkins in 6x6 blocks) --------
def make_balanced():
	N = worldSize

	carrotW = 4
	sunW = 1
	treeW = 3
	sun2W = 1

	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	x = 0
	appendStripe(cfg, Entities.Carrot, x, carrotW)
	x = x + carrotW

	appendStripe(cfg, Entities.Sunflower, x, sunW)
	x = x + sunW

	# Tree stripe as checkerboard points (Trees on alternating tiles)
	treePoints = []
	for xx in range(x, x + treeW):
		for yy in range(N):
			if (xx + yy) % 2 == 0:
				treePoints.append((xx, yy))
	cfg.append(cfgPoints(Entities.Tree, treePoints))
	x = x + treeW

	appendStripe(cfg, Entities.Sunflower, x, sun2W)
	x = x + sun2W

		# Remaining area is pumpkin blocks separated by sunflowers
	if x < N:
		addPumpkinBlocks(cfg, x, 0, N - x, N, Entities.Sunflower)
		

		# Ensure sunflowers still appear even if pumpkin blocks don’t fill remainder columns
		# (this is just aesthetic; remove if you prefer grass remainder)
		remW = (N - x) - S
		if remW > 0:
			appendStripe(cfg, Entities.Sunflower, x + S, remW)

	return cfg


# -------- Template 2: Horizontal bands (includes sunflowers, pumpkins in 6x6 blocks) --------
def make_horizontal():
	N = worldSize

	carrotH = 6
	sunH = 2
	pumpkinAreaH = 13

	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	cfg.append(cfgRect(Entities.Carrot, 0, 0, 0, carrotH))
	cfg.append(cfgRect(Entities.Sunflower, 0, carrotH, 0, sunH))

	y0 = carrotH + sunH
	addPumpkinBlocks(cfg, 0, y0, N, pumpkinAreaH, Entities.Sunflower)

	cfg.append(cfgRect(Entities.Tree, 0, y0 + pumpkinAreaH, 0, 0))
	return cfg
	


# -------- Template 3: Blocks + border (includes sunflowers, pumpkins in 6x6 blocks) --------
def make_blocks():
	N = worldSize
	last = N - 1

	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	# border (bush)
	cfg.append(cfgRect(Entities.Bush, 0, 0, 0, 1))        # top
	cfg.append(cfgRect(Entities.Bush, 0, last, 0, 1))     # bottom
	cfg.append(cfgRect(Entities.Bush, 0, 0, 1, 0))        # left
	cfg.append(cfgRect(Entities.Bush, last, 0, 1, 0))     # right

	# sunflower courtyard so this template always has sunflowers
	cfg.append(cfgRect(Entities.Sunflower, 2, 2, 8, 8))

	# carrot block
	cfg.append(cfgRect(Entities.Carrot, 2, 12, 8, 8))

		# pumpkin blocks separated by sunflowers
	addPumpkinBlocks(cfg, 12, 3, N - 12, N - 4, Entities.Sunflower)
	
	# add some trees as structure
	cfg.append(cfgRect(Entities.Tree, 10, 2, 2, N - 4))

	return cfg


# -------- Pattern 1: Checkerboard of 6x6 blocks (pumpkins only in 6x6 blocks) --------
def make_checkerboard():
	N = worldSize
	cfg = []
	cfg.append(cfgFill(Entities.Sunflower))  # separators are sunflowers

	step = S + GAP

	bx = 0
	bxIndex = 0
	while bx + S <= N:
		by = 0
		byIndex = 0
		while by + S <= N:
			if (bxIndex + byIndex) % 2 == 0:
				cfg.append(cfgRect(Entities.Pumpkin, bx, by, S, S))
			else:
				cfg.append(cfgRect(Entities.Carrot, bx, by, S, S))
			by = by + step
			byIndex = byIndex + 1
		bx = bx + step
		bxIndex = bxIndex + 1

	return cfg
	


# -------- Pattern 2: Diagonal bands of 6x6 blocks (includes sunflowers) --------
def make_diagonal_bands():
	N = worldSize
	cfg = []
	cfg.append(cfgFill(Entities.Sunflower))  # separators are sunflowers

	step = S + GAP

	bx = 0
	bxIndex = 0
	while bx + S <= N:
		by = 0
		byIndex = 0
		while by + S <= N:
			b = (bxIndex + byIndex) % 5

			if b == 0:
				c = Entities.Carrot
			elif b == 1:
				c = Entities.Sunflower
			elif b == 2:
				c = Entities.Tree
			elif b == 3:
				c = Entities.Bush
			else:
				c = Entities.Pumpkin

			cfg.append(cfgRect(c, bx, by, S, S))

			by = by + step
			byIndex = byIndex + 1
		bx = bx + step
		bxIndex = bxIndex + 1

	return cfg
	


# -------- Pattern 3: Bullseye rings + centre 6x6 pumpkin patch (includes sunflowers) --------
def make_bullseye():
	N = worldSize
	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	# outer ring (Bush)
	cfg.append(cfgRect(Entities.Bush, 0, 0, 0, 1))
	cfg.append(cfgRect(Entities.Bush, 0, N - 1, 0, 1))
	cfg.append(cfgRect(Entities.Bush, 0, 0, 1, 0))
	cfg.append(cfgRect(Entities.Bush, N - 1, 0, 1, 0))

	# sunflower ring at margin 2
	m = 2
	w = N - (2 * m)
	h = N - (2 * m)
	cfg.append(cfgRect(Entities.Sunflower, m, m, w, 1))
	cfg.append(cfgRect(Entities.Sunflower, m, m + h - 1, w, 1))
	cfg.append(cfgRect(Entities.Sunflower, m, m, 1, h))
	cfg.append(cfgRect(Entities.Sunflower, m + w - 1, m, 1, h))

	# tree ring at margin 4
	m = 4
	w = N - (2 * m)
	h = N - (2 * m)
	cfg.append(cfgRect(Entities.Tree, m, m, w, 1))
	cfg.append(cfgRect(Entities.Tree, m, m + h - 1, w, 1))
	cfg.append(cfgRect(Entities.Tree, m, m, 1, h))
	cfg.append(cfgRect(Entities.Tree, m + w - 1, m, 1, h))

	# centre pumpkin patch exactly 6x6
	size = 6
	cx = halfFloor(N - size)
	cy = halfFloor(N - size)
	cfg.append(cfgRect(Entities.Pumpkin, cx, cy, size, size))

	return cfg


# ---- Ready-to-use configs ----
balanced = make_balanced()
horizontal = make_horizontal()
blocks = make_blocks()

checkerboard = make_checkerboard()
diagonal_bands = make_diagonal_bands()
bullseye = make_bullseye()
# dev_farmConfig.py
# Rules implemented:
# - Pumpkins only ever appear inside full 6x6 blocks.
# - Every template includes sunflowers.
# - Optional: companion-aware planting is handled at runtime (see note at bottom).

from setup import *

S = 6  # pumpkin block size

def cfgFill(crop):
	return {"type": "fill", "crop": crop}

def cfgRect(crop, x, y, w, h):
	# NOTE: In your mapFromConfig, w==0 and h==0 mean "to edge".
	return {"type": "rect", "crop": crop, "x": x, "y": y, "w": w, "h": h}

def cfgPoints(crop, points):
	return {"type": "points", "crop": crop, "points": points}

def appendStripe(cfg, crop, x, w):
	# vertical stripe, full height
	if w > 0:
		cfg.append(cfgRect(crop, x, 0, w, 0))

GAP = 1   # distance between 6x6 blocks (1 tile of separator crop)
S = 6     # block size

def addPumpkinBlocks(cfg, x0, y0, w, h, sepCrop):
	N = worldSize

	if w == 0:
		w = N - x0
	if h == 0:
		h = N - y0

	# Fill the entire pumpkin zone with separator crop first (sunflowers recommended)
	cfg.append(cfgRect(sepCrop, x0, y0, w, h))

	xMax = x0 + w
	yMax = y0 + h

	step = S + GAP

	xx = x0
	while xx + S <= xMax:
		yy = y0
		while yy + S <= yMax:
			cfg.append(cfgRect(Entities.Pumpkin, xx, yy, S, S))
			yy = yy + step
		xx = xx + step
		

def halfFloor(n):
	h = 0
	while n >= 2:
		n = n - 2
		h = h + 1
	return h


# -------- Template 1: Balanced vertical bands (trees checkerboard, pumpkins in 6x6 blocks) --------
def make_balanced():
	N = worldSize

	carrotW = 4
	sunW = 1
	treeW = 3
	sun2W = 1

	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	x = 0
	appendStripe(cfg, Entities.Carrot, x, carrotW)
	x = x + carrotW

	appendStripe(cfg, Entities.Sunflower, x, sunW)
	x = x + sunW

	# Tree stripe as checkerboard points (Trees on alternating tiles)
	treePoints = []
	for xx in range(x, x + treeW):
		for yy in range(N):
			if (xx + yy) % 2 == 0:
				treePoints.append((xx, yy))
	cfg.append(cfgPoints(Entities.Tree, treePoints))
	x = x + treeW

	appendStripe(cfg, Entities.Sunflower, x, sun2W)
	x = x + sun2W

		# Remaining area is pumpkin blocks separated by sunflowers
	if x < N:
		addPumpkinBlocks(cfg, x, 0, N - x, N, Entities.Sunflower)
		

		# Ensure sunflowers still appear even if pumpkin blocks don’t fill remainder columns
		# (this is just aesthetic; remove if you prefer grass remainder)
		remW = (N - x) - S
		if remW > 0:
			appendStripe(cfg, Entities.Sunflower, x + S, remW)

	return cfg


# -------- Template 2: Horizontal bands (includes sunflowers, pumpkins in 6x6 blocks) --------
def make_horizontal():
	N = worldSize

	carrotH = 6
	sunH = 2
	pumpkinAreaH = 13

	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	cfg.append(cfgRect(Entities.Carrot, 0, 0, 0, carrotH))
	cfg.append(cfgRect(Entities.Sunflower, 0, carrotH, 0, sunH))

	y0 = carrotH + sunH
	addPumpkinBlocks(cfg, 0, y0, N, pumpkinAreaH, Entities.Sunflower)

	cfg.append(cfgRect(Entities.Tree, 0, y0 + pumpkinAreaH, 0, 0))
	return cfg
	


# -------- Template 3: Blocks + border (includes sunflowers, pumpkins in 6x6 blocks) --------
def make_blocks():
	N = worldSize
	last = N - 1

	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	# border (bush)
	cfg.append(cfgRect(Entities.Bush, 0, 0, 0, 1))        # top
	cfg.append(cfgRect(Entities.Bush, 0, last, 0, 1))     # bottom
	cfg.append(cfgRect(Entities.Bush, 0, 0, 1, 0))        # left
	cfg.append(cfgRect(Entities.Bush, last, 0, 1, 0))     # right

	# sunflower courtyard so this template always has sunflowers
	cfg.append(cfgRect(Entities.Sunflower, 2, 2, 8, 8))

	# carrot block
	cfg.append(cfgRect(Entities.Carrot, 2, 12, 8, 8))

		# pumpkin blocks separated by sunflowers
	addPumpkinBlocks(cfg, 12, 3, N - 12, N - 4, Entities.Sunflower)
	
	# add some trees as structure
	cfg.append(cfgRect(Entities.Tree, 10, 2, 2, N - 4))

	return cfg


# -------- Pattern 1: Checkerboard of 6x6 blocks (pumpkins only in 6x6 blocks) --------
def make_checkerboard():
	N = worldSize
	cfg = []
	cfg.append(cfgFill(Entities.Sunflower))  # separators are sunflowers

	step = S + GAP

	bx = 0
	bxIndex = 0
	while bx + S <= N:
		by = 0
		byIndex = 0
		while by + S <= N:
			if (bxIndex + byIndex) % 2 == 0:
				cfg.append(cfgRect(Entities.Pumpkin, bx, by, S, S))
			else:
				cfg.append(cfgRect(Entities.Carrot, bx, by, S, S))
			by = by + step
			byIndex = byIndex + 1
		bx = bx + step
		bxIndex = bxIndex + 1

	return cfg
	


# -------- Pattern 2: Diagonal bands of 6x6 blocks (includes sunflowers) --------
def make_diagonal_bands():
	N = worldSize
	cfg = []
	cfg.append(cfgFill(Entities.Sunflower))  # separators are sunflowers

	step = S + GAP

	bx = 0
	bxIndex = 0
	while bx + S <= N:
		by = 0
		byIndex = 0
		while by + S <= N:
			b = (bxIndex + byIndex) % 5

			if b == 0:
				c = Entities.Carrot
			elif b == 1:
				c = Entities.Sunflower
			elif b == 2:
				c = Entities.Tree
			elif b == 3:
				c = Entities.Bush
			else:
				c = Entities.Pumpkin

			cfg.append(cfgRect(c, bx, by, S, S))

			by = by + step
			byIndex = byIndex + 1
		bx = bx + step
		bxIndex = bxIndex + 1

	return cfg
	


# -------- Pattern 3: Bullseye rings + centre 6x6 pumpkin patch (includes sunflowers) --------
def make_bullseye():
	N = worldSize
	cfg = []
	cfg.append(cfgFill(Entities.Grass))

	# outer ring (Bush)
	cfg.append(cfgRect(Entities.Bush, 0, 0, 0, 1))
	cfg.append(cfgRect(Entities.Bush, 0, N - 1, 0, 1))
	cfg.append(cfgRect(Entities.Bush, 0, 0, 1, 0))
	cfg.append(cfgRect(Entities.Bush, N - 1, 0, 1, 0))

	# sunflower ring at margin 2
	m = 2
	w = N - (2 * m)
	h = N - (2 * m)
	cfg.append(cfgRect(Entities.Sunflower, m, m, w, 1))
	cfg.append(cfgRect(Entities.Sunflower, m, m + h - 1, w, 1))
	cfg.append(cfgRect(Entities.Sunflower, m, m, 1, h))
	cfg.append(cfgRect(Entities.Sunflower, m + w - 1, m, 1, h))

	# tree ring at margin 4
	m = 4
	w = N - (2 * m)
	h = N - (2 * m)
	cfg.append(cfgRect(Entities.Tree, m, m, w, 1))
	cfg.append(cfgRect(Entities.Tree, m, m + h - 1, w, 1))
	cfg.append(cfgRect(Entities.Tree, m, m, 1, h))
	cfg.append(cfgRect(Entities.Tree, m + w - 1, m, 1, h))

	# centre pumpkin patch exactly 6x6
	size = 6
	cx = halfFloor(N - size)
	cy = halfFloor(N - size)
	cfg.append(cfgRect(Entities.Pumpkin, cx, cy, size, size))

	return cfg

# -------- Pattern 4: Max 6x6 pumpkin grid with alternating separator crops --------
# Change this to whatever you want the "non-sunflower" separators to be.
ALT_SEP = Entities.Tree

def make_max_pumpkins(altCrop):
	N = worldSize
	cfg = []

	# Base layer = alt crop everywhere
	cfg.append(cfgFill(altCrop))

	step = S + GAP

	def isSepCell(x, y):
		rx = x % step
		ry = y % step
		inGapX = (rx >= S) and (rx < S + GAP)
		inGapY = (ry >= S) and (ry < S + GAP)
		return inGapX or inGapY

	# Checkerboard the separator cells: sunflower on half, altCrop on the rest (already filled)
	sunPts = []
	for x in range(N):
		for y in range(N):
			if isSepCell(x, y):
				if (x + y) % 2 == 0:
					sunPts.append((x, y))
	cfg.append(cfgPoints(Entities.Sunflower, sunPts))

	# Pumpkin blocks (as many full 6x6 blocks as fit)
	bx = 0
	while bx + S <= N:
		by = 0
		while by + S <= N:
			cfg.append(cfgRect(Entities.Pumpkin, bx, by, S, S))
			by = by + step
		bx = bx + step

	return cfg

# ---- Ready-to-use configs ----
balanced = make_balanced()
horizontal = make_horizontal()
blocks = make_blocks()

checkerboard = make_checkerboard()
diagonal_bands = make_diagonal_bands()
bullseye = make_bullseye()

max_pumpkins = make_max_pumpkins(ALT_SEP)
