import pygame
import os

Base_Img_Path = 'data/images/'


def load_image(location):
    img = pygame.image.load(Base_Img_Path + location).convert()
    
    if 'entities' in location or 'text' in location :  #Makes the background see through depending on the image 
        img.set_colorkey((255,255,255)) 
    else:
        img.set_colorkey((0,0,0))
    return img

def load_images(location): #creates a list of all the images of that type
    images = []
    for img_name in sorted(os.listdir(Base_Img_Path + location)): 
        images.append(load_image(location + '/' + img_name))
    return images

class Animation: # this class will loop and play the necessary animations at speeds which can be changed depending on the value of image_duration variable
    def __init__(self,images,image_duration = 5, loop = True):
        self.images = images
        self.image_duration = image_duration
        self.loop = loop
        self.done = False
        self.frame = 0
    
    def copy(self):
        return Animation(self.images,self.image_duration,self.loop)
    
    def update(self):
        if self.loop:
            self.frame = (self.frame + 1) % (self.image_duration * len(self.images))
        else:
            self.frame = min(self.frame + 1 ,self.image_duration * len(self.images)-1)
            if self.frame >= self.image_duration * len(self.images)-1:
                self.done = True


                
                
    def image(self):
        return self.images[int(self.frame/ self.image_duration)]
    
def update_audio_volumes(self,volume_modifier):
# Adjusting the volume for all sound effects based on the volume_modifier
    self.sfx['ambience'].set_volume(0.2 * volume_modifier)
    self.sfx['hit'].set_volume(0.8 * volume_modifier)
    self.sfx['dodge'].set_volume(0.3 * volume_modifier)
    self.sfx['jump'].set_volume(0.7 * volume_modifier)
    self.sfx['powerup'].set_volume(1 * volume_modifier)
    self.sfx['attack'].set_volume(0.9 * volume_modifier)
    self.sfx['heal'].set_volume(0.8 * volume_modifier)
    
def background_to_load(self):
    if self.player.health <= 0:
        self.SmallScreen.blit(self.assets['death_screen'],(0,0))
    elif self.won:
        self.SmallScreen.blit(self.assets['win_screen'],(0,0))
    elif self.tilemap.level_to_load == 'BOSS.json':
        self.SmallScreen.blit(self.assets['boss_background'], (0,0))    
    elif self.tilemap.level_to_load in ['map.json','level4.json','level3-alt.json','level3.json']:                
        self.SmallScreen.blit(self.assets['Forest_background'], (0,0))
    elif self.tilemap.is_on_alt_path:
        self.SmallScreen.blit(self.assets['dark_background'], (0,0))
    else:
        self.SmallScreen.blit(self.assets['Cloud_background'],(0,0))

def load_level_adjust_brightness(self):
    adjusted_screen = pygame.transform.scale(self.SmallScreen, self.screen.get_size())

    # Creates a transparent brightness surface which is changed to edit how bright the game is 
    brightness_surface = pygame.Surface(adjusted_screen.get_size()).convert_alpha()


    brightness_value = int(255 * (self.brightness_modifier - 1))  # transforms the brightnes modifier whic is changed in the main game 
    if brightness_value > 0: # Brightens the image
        brightness_surface.fill((brightness_value, brightness_value, brightness_value))  # Brightens the image
        adjusted_screen.blit(brightness_surface, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    elif brightness_value < 0:
        brightness_surface.fill((-brightness_value, -brightness_value, -brightness_value))  # Darkens the image
        adjusted_screen.blit(brightness_surface, (0, 0), special_flags=pygame.BLEND_RGB_SUB)

    self.screen.blit(adjusted_screen, (0, 0))
