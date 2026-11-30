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