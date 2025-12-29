def goHome():
	x, y = get_pos_x(), get_pos_y()
	for i in range(y):
		move(South)
	for i in range(x):
		move(West)

def goTo(x, y):
	_x, _y = get_pos_x(), get_pos_y()
	for i in range(abs(_x - x)):
		if x < _x:
			move(West)
		else:
			move(East)
	for i in range(abs(_y - y)):
		if y < _y:
			move(South)
		else:
			move(North)
			
def safeMove(dir, x, y, N):
	# returns (newX, newY)
	if dir == North:
		if y == N - 1:
			return (x, y)
		move(North)
		return (x, y + 1)

	if dir == South:
		if y == 0:
			return (x, y)
		move(South)
		return (x, y - 1)

	if dir == East:
		if x == N - 1:
			return (x, y)
		move(East)
		return (x + 1, y)

	if dir == West:
		if x == 0:
			return (x, y)
		move(West)
		return (x - 1, y)

	return (x, y)
	