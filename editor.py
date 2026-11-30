import sys
import pygame
from Scripts.utility import load_images, load_image
from Scripts.tilemap import Tilemap

SCALE = 2 # determines the amount each pixel will be scaled up by ( to do with small screen)


class Editor:
    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((640,480)) # creation of a window at chosen reolution
        pygame.display.set_caption('Level Creator')

        self.SmallScreen = pygame.Surface((320,240)) #Generates an empty image - used to manually resize objects anf thus gives game more styilised look
        
        self.clock = pygame.time.Clock() 
        self.map_name = '' #you enter the name of the map you want to edit 
     
        #the available assets for the 
        self.assets = { 
            'decoration' : load_images('tiles/decoration'),
            'grass' : load_images('tiles/grass'),         
            'stone' : load_images('tiles/stone'),
            'door' : load_images('tiles/door'),
            'door/alt' : load_images('tiles/alt_door'),
            'powerups' : load_images('tiles/power-up'),
            'spawners' : load_images('tiles/spawners'),
            'text' : load_images('tiles/text'),
        }


        
        self.tilemap = Tilemap(self,tile_size = 16)      
        self.list_of_tiles = list(self.assets)
        self.tile_type = 0
        self.tile_variant = 0
        self.clicking = False
        self.right_clicking = False
        self.shift = False

    def run(self):  


        try:           
            self.map_name = (input('Enter map name: ')+ '.json') #you enter the name of the map you want to edit
            self.tilemap.load(self.map_name)                
        except FileNotFoundError: 
            pass #ensures no errror occurs if none is found also ensures that a new level is created under the name that is inputted if it does not exist already  

        while True:            
            self.SmallScreen.fill((255,255,255))
            
            self.tilemap.render(self.SmallScreen)
            
            
            current_tile = self.assets[self.list_of_tiles[self.tile_type]][self.tile_variant].copy() # will select the current tile variant 
            self.SmallScreen.blit(current_tile, (5,5)) # displays the current item in use in the top left 
            current_tile.set_alpha(170) # will make tthe selected objet slightly transparant
 
            mouse_position = pygame.mouse.get_pos()
            mouse_position = (mouse_position[0] / SCALE, mouse_position[1] / SCALE) # as their is a "small screen" which size doubles the mouse pixel position needs to be halved in order to make is accurate 
            tile_position =(int(mouse_position[0] // self.tilemap.tile_size) , int(mouse_position[1] // self.tilemap.tile_size))
 
            if self.clicking == True:
                self.tilemap.tilemap[str(tile_position[0]) + ';' + str(tile_position[1])] = {'type': self.list_of_tiles[self.tile_type], 'variant': self.tile_variant, 'pos' : tile_position}  
            if self.right_clicking == True:
                tile_location = str(tile_position[0]) + ';' + str(tile_position[1])
                if tile_location in self.tilemap.tilemap: # checks whether there is a tile in that location
                    del self.tilemap.tilemap[tile_location]
            
            
            self.SmallScreen.blit(current_tile, (tile_position[0] * self.tilemap.tile_size, tile_position[1] * self.tilemap.tile_size)) 
             

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit
                
                if event.type == pygame.MOUSEBUTTONDOWN :
                    if event.button == 1:
                        self.clicking = True
                    if event.button == 3:
                        self.right_clicking = True
                    if self.shift:
                        if event.button == 4:
                            self.tile_variant = (self.tile_variant - 1) % len(self.assets[self.list_of_tiles[self.tile_type]]) # modulo function ensures the list list 
                        if event.button == 5:
                            self.tile_variant = (self.tile_variant + 1) % len(self.list_of_tiles)
                    else:
                        if event.button == 4:
                            self.tile_type = (self.tile_type - 1) % len(self.list_of_tiles) # modulo function ensures the list list 
                            self.tile_variant = 0 
                        if event.button == 5:
                            self.tile_type = (self.tile_type + 1) % len(self.list_of_tiles)
                            self.tile_variant = 0
                
                
                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.clicking = False
                    if event.button == 3:
                        self.right_clicking = False
                    
                
            
                
                
                
                if event.type == pygame.KEYDOWN: #handling user input
                    
                    
                    if event.key == pygame.K_s:                   
                        self.tilemap.save(self.map_name)
                        print("saved")
                    if event.key == pygame.K_LSHIFT:
                        self.shift = True  
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_LSHIFT:
                        self.shift = False    
        
              
            self.screen.blit(pygame.transform.scale(self.SmallScreen, self.screen.get_size()),(0,0))
            pygame.display.update()
            self.clock.tick(60) # ensuring the game runs at 60 fps

Editor().run()