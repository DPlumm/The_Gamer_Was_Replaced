def tillIfNotTilled():
	if get_ground_type() != Grounds.Soil:
		till()

def untillIfTilled():
	if get_ground_type() != Grounds.Grassland:
		till()
		
def plantIfNotPlanted(crop):
		if get_entity_type() != crop:
			plant(crop)	
			
def plantGrass():
	untillIfTilled()
		
def plantCarrot():
	tillIfNotTilled()
	plantIfNotPlanted(Entities.Carrot)
	
def plantBush():
	untillIfTilled()
	plantIfNotPlanted(Entities.Bush)

def plantTree():
	untillIfTilled()
	plantIfNotPlanted(Entities.Tree)

def plantPumpkin():
	tillIfNotTilled()
	plantIfNotPlanted(Entities.Pumpkin)
	
def plantSunflower():
	tillIfNotTilled()
	plantIfNotPlanted(Entities.Sunflower)
	
		
def prepAndPlant(crop):
	if crop == Entities.Bush:
		plantBush()
	if crop == Entities.Carrot:
		plantCarrot()
	if crop == Entities.Grass:
		plantGrass()
	if crop == Entities.Pumpkin:
		plantPumpkin()
	if crop == Entities.Sunflower:
		plantSunflower()
	if crop == Entities.Tree:
		plantTree()
		
		
	
	