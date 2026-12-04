import sys
import pygame
from Scripts.entities import PhysicsEntity, Player, StatsBar, Enemy,Boss
from Scripts.utility import load_image , load_images,update_audio_volumes,Animation,background_to_load,load_level_adjust_brightness
from Scripts.tilemap import Tilemap
class game:
    def __init__(self):
        pygame.init()
      

        self.screen = pygame.display.set_mode((640,480)) # creation of a window at chosen reolution
        pygame.display.set_caption('Ironclad')

        self.SmallScreen = pygame.Surface((320,240)) #Generates an empty image - used to manually resize objects anf thus gives game more styilised look
        
        self.clock = pygame.time.Clock() 

        self.movement = [False,False] # self.movement[0] represents left movement whereas self.movement[1] is movement to the right
        self.speed_coefficient = 1
        
        
        self.assets = {
            'decoration' : load_images('tiles/decoration'),
            'grass' : load_images('tiles/grass'),
            'large_decoration' : load_images('tiles/large_decoration'),
            'stone' : load_images('tiles/stone'),
            'player': load_image('entities/player.png'),  # loads the images of the player
            'start_screen' : load_image('start-screen.png'), # all the backgrounds for the game
            'Forest_background' : load_image('Forestbackground.png'),
            'Cloud_background' : load_image('background.png'),
            'dark_background' : load_image('Alt-background.png'),
            'boss_background' : load_image('boss-background.png'),         
            'death_screen' : load_image('deathscreen.jpg'),
            'win_screen' : load_image('Win-screen.png'), 
            'options_screen' : load_image('options-screen.jpg'),
            'boss/idle': Animation(load_images('entities/boss/idle'), image_duration = 14),#the animations for the boss
            'boss/run': Animation(load_images('entities/boss/run'), image_duration = 14),
            'enemy/idle': Animation(load_images('entities/enemy/idle'), image_duration = 14),#the animations for the enemies
            'enemy/run': Animation(load_images('entities/enemy/run'), image_duration =14),            
            'player/idle': Animation(load_images('entities/player/idle'), image_duration = 14), # the animations for the player
            'player/run': Animation(load_images('entities/player/run'), image_duration =14),
            'player/jump': Animation(load_images('entities/player/jump')),
            'player/block': Animation(load_images('entities/player/block'), loop= False),
            'door' : load_images('tiles/door'),
            'door/alt' : load_images('tiles/alt_door'),
            'powerups' : load_images('tiles/power-up'),
            'text' : load_images('tiles/text'),
        }


        self.sfx = { #dictionary for the sounds in the game
            'jump': pygame.mixer.Sound('data/sfx/jump.wav'),
            'dodge': pygame.mixer.Sound('data/sfx/dash.wav'),
            'hit': pygame.mixer.Sound('data/sfx/hit.wav'),
            'ambience': pygame.mixer.Sound('data/sfx/ambience.wav'),
            'powerup' : pygame.mixer.Sound('data/sfx/Powerup.mp3'),
            'attack' : pygame.mixer.Sound('data/sfx/attack.mp3'),
            'heal' : pygame.mixer.Sound('data/sfx/heal.mp3'),
        }

        self.sfx['ambience'].set_volume(0.2) # the volkume modifier means the player can c=hange the audio for the game 
        self.sfx['hit'].set_volume(0.8 )
        self.sfx['dodge'].set_volume(0.3 )
        self.sfx['jump'].set_volume(0.7 )
        self.sfx['powerup'].set_volume(1)
        self.sfx['attack'].set_volume(0.9 )
        self.sfx['heal'].set_volume(0.8 )

             
        self.player = Player(self,(25,220), (12,12)) # gives the player physics + adds the dimensions of the physics object 
        self.tilemap = Tilemap(self,tile_size = 16)
        self.won = False
        self.brightness_modifier = 1.13
        

    def start(self):
        self.SmallScreen.blit(self.assets['start_screen'],(0,0))
        while True:
            self.tilemap.render(self.SmallScreen)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit
                
                if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_RETURN:
                                self.run()
                            if event.key == pygame.K_ESCAPE:
                                pygame.quit()
                                sys.exit()
                            if event.key == pygame.K_DOWN:
                                self.options()

            load_level_adjust_brightness(self)
            pygame.display.update()
            self.clock.tick(60)

    def options(self):
        self.SmallScreen.blit(self.assets['options_screen'],(0,0))
        volume_modifier = 1
        while True:
            self.tilemap.render(self.SmallScreen)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit
                if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_DOWN:
                                if volume_modifier > 0.1: #ensures the volume cannot go below 0
                                    volume_modifier -= 0.1 #will decrease the coeffecient of the sound
                                update_audio_volumes(self,volume_modifier)                                                      
                                self.sfx['dodge'].play()
                            
                            if event.key == pygame.K_UP:
                                volume_modifier += 0.1                          
                                update_audio_volumes(self,volume_modifier)
                                self.sfx['dodge'].play()    
                                
                            if event.key == pygame.K_ESCAPE:
                                self.start()
                                return(update_audio_volumes(self,volume_modifier)) 
                            
                            if event.key == pygame.K_w:
                                self.brightness_modifier = min(1.7, self.brightness_modifier + 0.05)  # ensures the brighntess cannot go too high

                            if event.key == pygame.K_s:
                                self.brightness_modifier = max(0.5, self.brightness_modifier - 0.05)      # ensures the brighntess cannot go too low



            load_level_adjust_brightness(self)
            pygame.display.update()
            self.clock.tick(60)
        
        


    def run(self):  
        
        
        pygame.mixer.music.load('data/music.wav')
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1) #causes the music to loop forever

        self.sfx['ambience'].play(-1)
        
        while True:
        
            background_to_load(self)
           
          
        
            
            if self.player.health >= 0 and (not self.won):
                   
                self.tilemap.render(self.SmallScreen) #Images are projected onto the "small screen" and then resized up in ordere to provide the game a more pixelated feel 
               
                if self.tilemap.has_stage_changed:
                    
                    self.tilemap.load(self.tilemap.level_to_load) # loads the current level
                    
                    self.enemies =[]
                    self.boss = []
                    for spawner in self.tilemap.extract([('spawners',1),('spawners',2)], keep = False):
                        if spawner['variant'] == 1 :
                            self.enemies.append(Enemy(self, spawner['pos'], (9,9)))
                        if spawner['variant'] == 2:
                            self.boss.append(Boss(self,spawner['pos'],(16,14)))
                        else:
                            pass
            
            
                for enemy in self.enemies.copy():
                    kill = enemy.update(self.tilemap, (0,0))
                    enemy.render(self.SmallScreen)
                    if kill:#if an enemy is colliided with it dies
                        self.enemies.remove(enemy)
            
                for boss in self.boss.copy():
                    damage = boss.update(self.tilemap,(0,0))
                    boss.render(self.SmallScreen)
                    boss.stats_bar.draw(self.SmallScreen, width = 120)
                    if damage:
                        boss.health -= 3 # each time the boss collides with the player whilst they are attacking they lost health
                    if boss.health <= 0: # if the boss's health goes below 0 it dies 
                        self.boss.remove(boss)
                        self.won = True

                        
                #code for representing the player and the stats bar           
                self.player.update(self.tilemap, ((self.speed_coefficient*(self.movement[1] - self.movement[0])), 0)) # ensures that holding both keys will cause the character not to move
                self.player.render(self.SmallScreen)
                self.player.stats_bar.draw(self.SmallScreen) 
                self.player.stats_bar.health_display(self.SmallScreen,self.player.number_of_heals)
                  
                  
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit
                if event.type == pygame.KEYDOWN: #handling user input
                    if event.key == pygame.K_a:
                        self.movement[0] = True #Moving to the left
                    if event.key == pygame.K_d:
                        self.movement[1] = True
                    if event.key == pygame.K_w : # all of the player inputs
                        self.player.jump()

                    if event.key == pygame.K_j:
                        self.player.dodge()
                        
                    if event.key == pygame.K_l:
                        self.player.block()    
                    
                    if event.key == pygame.K_k:
                        self.player.attack()
                    
                    if event.key == pygame.K_h:
                        self.player.heal()
                     
                     
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_a : # moving to the right 
                        self.movement[0] = False
                    if event.key == pygame.K_d :
                        self.movement[1] = False
                    if event.key == pygame.K_l :
                        self.player.can_be_hit = True
                        self.player.blocking = False
        
                if self.player.blocking:
                    self.movement[1] = False
                    self.movement[0] = False
            
            #code for the death screen and win screen
            if self.player.health<= 0 or self.won:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        pygame.quit()
                        game().start()
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit
                        
            
            load_level_adjust_brightness(self) # the screen with the brightness modifier 
           
           
           
            pygame.display.update()# updates the display
            self.clock.tick(60) # ensuring the game runs at 60 fps

game().start()
