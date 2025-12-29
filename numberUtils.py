def ordinal(n):
	last_two = n % 100      # 0..99
	last = n % 10           # 0..9
	
	if last_two // 10 == 1:
		suffix = "th"
	elif last == 1:
		suffix = "st"
	elif last == 2:
		suffix = "nd"
	elif last == 3:
		suffix = "rd"
	else:
		suffix = "th"

	return str(n) + suffix
	