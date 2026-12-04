import pygame
import json


AREAS_OF_PLAYER = [(-1,0), (-1,-1), (0,-1), (1,-1), (1,0), (0,0), (-1,1), (0,1), (1,1)] #all the possible 1 tile offsets arround the player in order to calculate collisons 
TILES_WITH_PHYSICS = {'grass' ,'stone'} # assigns values with this type to have physics + a form of optimisation because its faster to find in a dictionary than a list 
TRANSITION_TILES = {'door','door/alt'}

STAGE_ORDER = ['INTRO.json','level1.json','Level2.json','map.json','level3.json','level4.json','level3-alt.json','BOSS.json']
ALT_STAGE_ORDER = ['level1-alt.json','level2-alt.json','lastlevel.json','BOSS.json']
class Tilemap:
    def __init__(self,game, tile_size=16):
        self.tile_size = tile_size
        self.game = game
        self.tilemap = {} # the actual collidable tiles of the game e.g the floor
        self.current_stage = 0
        self.level_to_load = 'INTRO.json'
        
        self.has_stage_changed = True
        self.is_on_alt_path = False
        self.player_has_jump_powerup = False


    def extract(self, id_pair_list, keep=False): # returns the pixel location of a certian type of tile on the tile map 
        matches = []
        
        for location in list(self.tilemap):
            tile = self.tilemap[location]
            if (tile['type'], tile['variant']) in id_pair_list:
                matches.append(tile.copy())
                matches[-1]['pos'] = matches[-1]['pos'].copy()  
                matches[-1]['pos'][0] *= self.tile_size # turns the tile from a tile map location into a pixel location
                matches[-1]['pos'][1] *= self.tile_size
                if keep == False:  
                   del self.tilemap[location]
        
        return matches
    
    def solid_tile_check(self,pos):
        tile_location = str(int(pos[0]// self.tile_size)) + ';' + str(int(pos[1]// self.tile_size)) # gives tile location ( converting pixels into grid)
        if tile_location in self.tilemap:
            if self.tilemap[tile_location]['type'] in  TILES_WITH_PHYSICS: # checks if it is a physics tile
                return self.tilemap[tile_location]

    
    def tiles_near_player(self, pos): # a form of optimisation as only scanning the tiles near the player
        tiles = [] # list of tiles near the player
        tile_loc = (int(pos[0] // self.tile_size), int(pos[1] // self.tile_size)) # converts pixel location into a grid location on the X axis and Y axis
        
        for areaOffset in AREAS_OF_PLAYER:
            check_loc = str(tile_loc[0] + areaOffset[0]) + ';' + str(tile_loc[1] + areaOffset[1]) # tile near the player in the x and y axis
            if check_loc in self.tilemap:
                tiles.append(self.tilemap[check_loc]) 
        return tiles
        
    def tile_player_is_on(self, pos):
        current_tile = {} 
        tile_loc = (int(pos[0] // self.tile_size), int(pos[1] // self.tile_size))
        check_loc = str(tile_loc[0]) + ';' + str(tile_loc[1])
        
        if check_loc in self.tilemap:
            current_tile = self.tilemap[check_loc]
        return current_tile
        
    
    def transtion_tiles(self,pos):               
        current_tile = self.tile_player_is_on(pos)           
        try:
            if current_tile['type'] in TRANSITION_TILES:               

                if current_tile['type'] == 'door':
                    self.current_stage = self.current_stage + 1 
                    self.level_to_load = str(STAGE_ORDER[self.current_stage])
                    self.has_stage_changed = True # if the value is true the player gets teleported to the bottom left of the screen
                    return self.level_to_load 
                elif current_tile['type'] == 'door/alt':
                    if self.is_on_alt_path:
                        self.current_stage = self.current_stage + 1 
                        self.level_to_load = str(ALT_STAGE_ORDER[self.current_stage])
                        self.has_stage_changed = True # if the value is true the player gets teleported to the bottom left of the screen
                        return self.level_to_load
                    else:
                        self.level_to_load = str(ALT_STAGE_ORDER[0]) # the first time the player stands over the alternate door
                        self.is_on_alt_path = True
                        self.has_stage_changed = True
                        self.current_stage = 0
                        return self.level_to_load

            else:
                self.has_stage_changed = False #if the player isnt stood over a door 
                    

        except KeyError:
            self.has_stage_changed = False # if the player is stood over nothing 

        
    def powerups(self,pos):
        current_tile = self.tile_player_is_on(pos)
        try:
            if current_tile['type'] == 'powerups': 
                if current_tile['variant'] == 0: # if the player has collided with the health powerup type
                    self.game.player.number_of_heals += 1
                    self.game.sfx['powerup'].play()
                
                if current_tile['variant'] == 1: # if the player has collided with the jump powerup type
                    self.player_has_jump_powerup = True
                    self.game.sfx['powerup'].play()
                
                if current_tile['variant'] == 2: # if the player has collided with the speed powerup type
                    self.game.speed_coefficient += 0.3
                    self.game.sfx['powerup'].play()
                    
                tile_location = str(int(pos[0]// self.tile_size)) + ';' + str(int(pos[1]// self.tile_size))
                if tile_location in self.tilemap:
                    del self.tilemap[tile_location]

        except KeyError:
            pass
    
    
    def Physics_For_Rect(self,pos):
        rects = []
        for tile in self.tiles_near_player(pos):
            if tile['type'] in TILES_WITH_PHYSICS:
                rects.append(pygame.Rect(tile['pos'][0] * self.tile_size, tile['pos'][1] * self.tile_size, self.tile_size, self.tile_size)) # code that rects the position of a tile with physics
                   
        
        return rects                 
             
    
    
    
    def save(self, path): #allows you to save a json file of the map made in the editor
        f = open(path, 'w')
        json.dump({'tilemap' : self.tilemap, 'tile_size': self.tile_size}, f)
        f.close()
    
    def load(self, path):
        f = open(path, 'r')
        map_data = json.load(f)
        f.close()
        
        self.tilemap = map_data['tilemap']
        self.tile_size = map_data['tile_size']


    
    def render(self,surf): 


        for I in self.tilemap: #will iterate over the dictionary and get the keys to find the tiles
            tile = self.tilemap[I]
            surf.blit(self.game.assets[tile['type']][tile['variant']],(tile['pos'][0] * self.tile_size,tile['pos'][1] * self.tile_size))


            
        