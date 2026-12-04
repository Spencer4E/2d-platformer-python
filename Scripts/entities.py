import pygame
import math 
import random


class PhysicsEntity: # the physics of the game
    def __init__(self, game, e_type, pos, size):
        self.game = game
        self.type = e_type
        self.pos = list(pos)
        self.size = size
        self.velocity = [0,0]
        self.collisions = {'up':False, 'down':False,'left':False, 'right':False} # dictionary to store previous collisions 
        self.action = ''
        self.animation_offset = (-3,-3)
        self.flip = False
        self.set_action('idle')
        
    
    
    def rect(self):
        return pygame.Rect(self.pos[0], self.pos[1], self.size[0], self.size[1])
    
    def set_action(self, action):
        if action != self.action:
            self.action = action
            self.animation = self.game.assets[self.type + '/' + self.action].copy()
            
    
    
    def update(self,tilemap, movement=(0,0)):
        frame_movement = (movement[0]+ self.velocity[0], movement[1] + self.velocity[1])
        self.collisions = {'up':False, 'down':False,'left':False, 'right':False} #previous collisions are updated every frame
        
        self.pos[0] += frame_movement[0]
        #collisions for the x axis
        entity_rect = self.rect()
        for rect in tilemap.Physics_For_Rect(self.pos): # handling collisions
            if entity_rect.colliderect(rect):
                if frame_movement[0] > 0: #moving to the right
                    entity_rect.right = rect.left
                    self.collisions['right'] = True
                if frame_movement[0] < 0:
                    entity_rect.left = rect.right
                    self.collisions['left'] = True
                self.pos[0] = entity_rect.x # reason this is done is rects only handle integers so cannot do sub pixel movement
         
        self.animation.update()
        self.pos[1] += frame_movement[1]
        #collisions for the y axis
        entity_rect = self.rect()
        for rect in tilemap.Physics_For_Rect(self.pos): # handling collisions
            if entity_rect.colliderect(rect):
                #collisions for the x axis
                if frame_movement[1] > 0: 
                    entity_rect.bottom = rect.top
                    self.collisions['down'] = True
                if frame_movement[1] < 0:
                    entity_rect.top = rect.bottom
                    self.collisions['up'] = True
                self.pos[1] = entity_rect.y # reason this is done is rects only handle integers so cannot do sub pixel movement
       
        


        self.velocity[1] = min(5, self.velocity[1] + 0.1) # allows the velocity of the play to change up to 5- the min function chooses the smaller value of the two parameters in order to ensure the smaller one is chosen
        
        if self.collisions['down'] or self.collisions['up']:
            self.velocity[1] = 0


        if movement[0] >0 :
            self.flip = False
        if movement[0] <0 :
            self.flip = True 

        
        
        

        if self.collisions['down'] or self.collisions['up']:
            self.velocity[1] = 0

        self.animation.update()

    def render(self , surf):
        surf.blit(pygame.transform.flip(self.animation.image(), self.flip, False), (self.pos[0] + self.animation_offset[0], self.pos[1] + self.animation_offset[1])) # a pygame function that allows the animation of the player to transform 

class Enemy(PhysicsEntity):
    def __init__(self, game, pos, size):
        super().__init__(game, 'enemy', pos, size)  
        self.walking = 0
        self.after_player = False
        
    def update(self,tilemap,movement =(0,0)):

        self.after_player = False
        distance_from_player = (self.pos[0] - self.game.player.pos[0], self.pos[1] - self.game.player.pos[1])
        if abs(distance_from_player[0]) < 85 and abs(distance_from_player[1]) < 20:
            self.after_player = True 
            
            if distance_from_player[0] <0:
                self.flip =  not self.flip
                if tilemap.solid_tile_check((self.rect().centerx + (-7 if self.flip else 7 ), self.pos[1] +23)):
                    movement = (movement[0] + 0.85,movement[1])
            if distance_from_player[0] > 0: 
                self.flip = self.flip
                if tilemap.solid_tile_check((self.rect().centerx + (-7 if self.flip else 7 ), self.pos[1] +23)):
                    movement = (movement[0] - 0.85,movement[1])
            if abs(distance_from_player[0]) < 7 and abs(distance_from_player[1]) <8 and self.game.player.can_be_hit:
                self.game.player.health -= 0.3   
       
       
       
        if self.walking and not self.after_player: #makes the enemies randomly walk
            
            if tilemap.solid_tile_check((self.rect().centerx + (-7 if self.flip else 7 ), self.pos[1] +23)): # returns whether there is a tile where the enemy will walk
                movement = (movement[0] - 0.5 if self.flip else 0.5,movement[1])
            else:
                self.flip = not self.flip

            self.walking = max(0, self.walking -1)
        elif random.random() < 0.01:
            self.walking = random.randint(30,120)
        
        super().update(tilemap, movement = movement)
      
      
        if self.pos[0] > 320 or self.pos[0] < 0 or self.pos[1] > 240:
            self.flip = not self.flip
        
        if movement[0] != 0:
            self.set_action('run')
        else:
            self.set_action('idle')

        
        
        if abs(self.game.player.dodging) >= 50 and self.game.player.attacking:
            if self.rect().colliderect(self.game.player.rect()):
                return True
                
                



    
class Player(PhysicsEntity):
        
    def __init__(self,game,pos,size):
        super().__init__(game,'player',pos,size) # inherits from the physics entity
        self.time_in_air = 0
        self.Can_Jump = False #Determines whether the player can jump or not#
        self.health = 100
        self.stamina = 100
        self.max_stamina = 100
        self.max_health = 100
        self.number_of_heals = 3
        self.dodging = 0
        self.can_be_hit = True
        self.attacking = False
        self.blocking = False

    def update(self,tilemap,movement = (0,0)):        
        super().update(tilemap  , movement=movement)      
        self.health = min(self.health, self.max_health) # ensures the players health cant go over 100
                
        if self.blocking:
            self.stamina = self.stamina - 0.25 # drains the players stamina as they block
            self.can_be_hit = False

        if self.stamina <= 0:
            self.can_be_hit = True
            self.blocking = False
        
        

        if self.stamina <= self.max_stamina and self.can_be_hit:    
            self.stamina += 0.35    
        
        self.time_in_air += 1            # manages whether or not the player is in the air 
        if self.collisions['down']:
            self.time_in_air = 0
            self.Can_Jump = True
           
        if self.blocking: # this decides what animation to play for the charactrer depending on what is happening to the character
            self.set_action('block')
            
        elif self.time_in_air > 4 or self.attacking :
            self.set_action('jump')
            self.Can_Jump = False
            
        elif movement[0] != 0:
            self.set_action('run')
        else:
            self.set_action('idle')     
               
        if tilemap.has_stage_changed:
            self.pos = list((30,200))    
            
        if self.pos[0] < 0:
            self.pos[0] = 0
        if self.pos[0] > 308:
            self.pos[0] = 308
        
        if self.pos[1] > 240:     
            self.pos = list((25,220))
            self.health -= 30



        self.stats_bar = StatsBar(self.health,self.stamina,self.max_stamina,self.max_health,10,10,True)
        







        if self.dodging > 0:
            self.can_be_hit = False
            
            if self.attacking:
                self.dodging = max(0, self.dodging - 3)
                if self.dodging == 0: # when the dodge value isd eventually zero for the first time the player can be thus hit again
                    self.can_be_hit = True
            else:
                self.dodging = max(0, self.dodging - 1) #continously decreases the dodge value until it is back to 0
                if self.dodging == 0: 
                    self.can_be_hit = True
        if self.dodging < 0 :
            self.can_be_hit = False
            
            if self.attacking:
                self.dodging = min(0,self.dodging + 3) # making it so the player 'dodging' whilst attacking moves slower 
                if self.dodging == 0:
                    self.can_be_hit = True
            else:
                self.dodging = min(0,self.dodging + 1) #continously INCREASES the dodge value until it is back to 0
                if self.dodging == 0:
                    self.can_be_hit = True

        
        if abs(self.dodging) > 50:
            self.velocity[0] = abs(self.dodging) / self.dodging * 8
            if abs(self.dodging) == 51: # makes it so the player slows down dodging in the last part of the dodge
                self.velocity[0] *= 0.1        
        
        
        
        if self.velocity[0] >0:
            self.velocity[0] = max(self.velocity[0] - 0.1,0)
                   
        else:            
            self.velocity[0] = min(self.velocity[0] + 0.1 , 0)
            


        if self.velocity[0] == 0 and self.attacking: # ensures the player attacks stop
            self.attacking = False
            self.can_be_hit = True
            
        
    
        

        tilemap.transtion_tiles(self.pos) #checks if the player tiles is a tile that moves the stage    
        tilemap.powerups(self.pos)
    
 
    
    def heal(self):
        if self.number_of_heals > 0 and (self.health >=0 and (not self.game.won)):
            self.game.sfx['heal'].play()
            self.number_of_heals -= 1
            self.health += 40
            

    def dodge(self):
        if self.stamina >0:                     
            if not self.dodging:
                self.game.sfx['dodge'].play()  
                self.stamina -= 30
                if self.flip:
                    self.dodging = -60
                else:
                    self.dodging = 60

    def block(self):
        if self.stamina> 0:
            if self.health >= 0 and  (not self.game.won):
                self.game.sfx['dodge'].play()
            self.blocking = True

    def attack(self):
        if self.stamina>0:
            if not self.dodging:
                self.game.sfx['attack'].play()
                self.attacking = True
                self.stamina -= 20
                if self.flip:
                    self.dodging = -60
                else:
                    self.dodging = 60
    
    def jump(self):
        if self.Can_Jump:
            self.game.sfx['jump'].play()
            if self.game.tilemap.player_has_jump_powerup: # makes the velocity higher if the player has the jump powerup - thus making the player jump higher
                self.velocity[1] = -4.25
            else:
                self.velocity[1] =-3.25 # makes the velocity upwards where gravity will then force it down
                


class Boss(PhysicsEntity):
    
    def __init__(self,game,pos,size):
        super().__init__(game,'boss',pos,size)
        self.health = 100
        self.max_health = 100
        self.walking = 0
        self.after_player = False
        
    def update(self,tilemap,movement =(0,0)):
        self.after_player = False
        distance_from_player = (self.pos[0] - self.game.player.pos[0], self.pos[1] - self.game.player.pos[1])
        
        
        self.stats_bar = StatsBar(self.health,0,0,self.max_health,160,10,False)
        
        
        if abs(distance_from_player[0]) < 100 and abs(distance_from_player[1]) < 20:
            self.after_player = True
            if distance_from_player[0] <0:
                self.flip =  not self.flip
                if tilemap.solid_tile_check((self.rect().centerx + (-7 if self.flip else 7 ), self.pos[1] +23)):
                    movement = (movement[0] + 1.15,movement[1])
            if distance_from_player[0] > 0: 
                self.flip = self.flip
                if tilemap.solid_tile_check((self.rect().centerx + (-7 if self.flip else 7 ), self.pos[1] +23)):
                    movement = (movement[0] - 1.15,movement[1])
            if abs(distance_from_player[0]) < 5 and abs(distance_from_player[1]) <8 and self.game.player.can_be_hit:
                self.game.player.health -= 0.35   
       
       
       
        if self.walking and not self.after_player: #makes the enemies randomly walk
            
            if tilemap.solid_tile_check((self.rect().centerx + (-7 if self.flip else 7 ), self.pos[1] +23)): # returns whether there is a tile where the enemy will walk
                movement = (movement[0] - 0.5 if self.flip else 0.5,movement[1])
            else:
                self.flip = not self.flip

            self.walking = max(0, self.walking -1)
        elif random.random() < 0.01:
            self.walking = random.randint(30,120)
        
        super().update(tilemap, movement = movement)
      
      
        if self.pos[0] > 320 or self.pos[0] < 0 or self.pos[1] > 240:
            self.flip = not self.flip
        
        if movement[0] != 0:
            self.set_action('run')
        else:
            self.set_action('idle')
        if abs(self.game.player.dodging) >= 50 and self.game.player.attacking:
            if self.rect().colliderect(self.game.player.rect()):
                return True
            
        
            



class StatsBar():

    def __init__(self,health,stamina,maxStamina,maxHealth,x,y,has_stamina,):
        self.max_stamina = maxStamina
        self.stamina = stamina
        self.max_health = maxHealth
        self.health = health
        self.x = x
        self.y = y
        self.has_stamina = has_stamina
        

    def draw(self,surface, width = 40):
        #calcultes the health ratio to display as the bar itself
        health_ratio = self.health / self.max_health
        pygame.draw.rect(surface, 'brown4', (self.x,self.y,width,10))
        pygame.draw.rect(surface, 'crimson',(self.x,self.y,(width*health_ratio),10))

        
        if self.has_stamina:
            stamina_ratio = self.stamina / self.max_stamina
            pygame.draw.rect(surface, 'darkgreen', (10,30,width,10))
            pygame.draw.rect(surface, 'chartreuse2',(10,30,(width*stamina_ratio),10))#

    def health_display(self,surface,number_of_heals):
        for number in range(number_of_heals):
            distance = (number * 10) + 10
            pygame.draw.rect(surface, 'crimson',(distance,50,8,10))