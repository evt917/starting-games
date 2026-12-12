import pygame, random, sys
pygame.init()
w,h=1200,800
s=pygame.display.set_mode((w,h))
clock=pygame.time.Clock()
font=pygame.font.SysFont("Arial",60)
font2=pygame.font.SysFont("Arial",40)
popup_font=pygame.font.SysFont("Arial",50)

heart=pygame.Surface((30,30), pygame.SRCALPHA)
pygame.draw.polygon(heart,(255,0,0),[(15,0),(30,10),(25,25),(15,30),(5,25),(0,10)])

def start_menu():
    buttons = [
        ("1v1", pygame.Rect(w//2-150, 200, 300, 70)),
        ("Bot: Medium", pygame.Rect(w//2-150, 300, 300, 70)),
        ("Bot: Hard", pygame.Rect(w//2-150, 400, 300, 70)),
        ("Practice", pygame.Rect(w//2-150, 500, 300, 70))
    ]

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for label, rect in buttons:
                    if rect.collidepoint(e.pos):
                        # show short intro screen for the selected mode
                        show_mode_intro(label)
                        return label

        s.fill((20,20,20))
        title = font.render("PONG", True, (255,255,255))
        s.blit(title, (w//2 - title.get_width()//2, 80))

        for label, rect in buttons:
            pygame.draw.rect(s, (80,80,80), rect)
            t = font2.render(label, True, (255,255,255))
            s.blit(t, (rect.x + rect.width//2 - t.get_width()//2,
                       rect.y + rect.height//2 - t.get_height()//2))

        pygame.display.flip()
        clock.tick(60)

def show_mode_intro(mode_label):
    # mapping of mode labels to intro texts
    msgs = {
        "1v1": "WASD for Left Player, Arrows for Right Player",
        "Bot: Medium": "More Lenient Bot For Solid Training.",
        "Bot: Hard": "Hard Bot with High Success Rates",
        "Practice": "The Ball Speed is Random Each Hit, Try to Get the Highest Score Possible!"
    }
    text = msgs.get(mode_label, "")
    duration = 6000
    start = pygame.time.get_ticks()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
        elapsed = pygame.time.get_ticks() - start
        if elapsed >= duration:
            break
        alpha = max(0, 255 - int(255 * (elapsed / duration)))

        s.fill((20,20,20))
        # render the message and apply fading alpha
        surf = font2.render(text, True, (255,255,255))
        surf.set_alpha(alpha)
        s.blit(surf, (w//2 - surf.get_width()//2, h//2 - surf.get_height()//2))

        pygame.display.flip()
        clock.tick(60)

def game(mode):
   
    lp=rp=h//2-80
    ps=160
   
    bx,by=w//2,h//2
    bvx,bvy=7,5
   
    ll,rl=2,2

    pu=None
    pua=None
    activate=None
    pu_time=None

    popup_text=""
    popup_alpha=0
    popup_start=0

    # determine mode specifics
    # bot_side: 'L' means bot controls left paddle; None means no bot
    bot_side = None
    if mode == "Bot: Medium":
        bot_side = "L"
        bot_speed = 6
        bot_error = 50
        bot_miss_chance = 0.09
    elif mode == "Bot: Hard":
        bot_side = "L"
        bot_speed = 7
        bot_error = 20
        bot_miss_chance = 0.007
    elif mode == "1v1":
        bot_side = None
        bot_speed = None
    elif mode == "Practice":
        bot_side = None
        bot_speed = None
    else:
        bot_side = None
        bot_speed = None

    practice = (mode == "Practice")
    practice_hits = 0

    def reset(dir):
        nonlocal bx,by,bvx,bvy
        bx,by=w//2,h//2
        bvx=dir*7
        bvy=random.choice([-5,5])

    def spawn():
        nonlocal pu
        if pu or random.random()>0.002: return
        pu=[random.randint(200,w-200),random.randint(200,h-200),25]

    # In practice mode we won't decrement lives; instead we speed ball on each successful hit
    while True:
        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                pygame.quit(); sys.exit()

        k=pygame.key.get_pressed()
        if bot_side != "L":
            if k[pygame.K_w]: lp-=8
            if k[pygame.K_s]: lp+=8
        if k[pygame.K_UP]: rp-=8
        if k[pygame.K_DOWN]: rp+=8
        if bot_side == "L":
            target = by + random.randint(-bot_error, bot_error)
         
            if random.random() < bot_miss_chance:
                target += random.randint(150,350) * (1 if random.random() < 0.5 else -1)
            if lp + ps//2 < target:
                lp += bot_speed
            elif lp + ps//2 > target:
                lp -= bot_speed

        lp=max(0,min(h-ps,lp))
        rp=max(0,min(h-ps,rp))

        bx+=bvx
        by+=bvy
        if by<0 or by>h: bvy=-bvy

        # hits
        hitL = (bx < 60 and lp < by < lp+ps)
        hitR = (bx > w-60 and rp < by < rp+ps)

        if hitL:
            bvx = -bvx
            # apply active powerup if assigned to left
            if activate=="L":
                if pua=="speed":
                    bvx = int(bvx * 1.5) if abs(bvx)>0 else bvx
                if pua=="size":
                    ps += 50
                activate=None
            # in practice mode left is a wall, so this branch won't normally trigger

        if hitR:
            bvx = -bvx
            # in practice mode, increase speed each successful hit
            if practice:
                # set a random speed (magnitude 5-20) on each hit
                speed = random.randint(5,20)
                # ball is now moving left after bounce, so make bvx negative
                bvx = -speed if bvx < 0 else -speed
                practice_hits += 1
            if activate=="R":
                if pua=="speed":
                    bvx = int(bvx * 1.5) if abs(bvx)>0 else bvx
                if pua=="size":
                    ps += 50
                activate=None

        # scoring and wall behavior
        if bx < 0:
            if practice:
                # bounce off left wall in practice mode and slightly increase speed
                bx = 0
                bvx = -bvx
                if bvx > 0:
                    bvx += 1
                else:
                    bvx -= 1
                bvx = max(-25, min(25, bvx))
            else:
                rl -= 1
                if rl == 0:
                    return "Right Player Wins"
                reset(1)

        if bx > w:
            if practice:
                # practice mode ends the game on a miss
                return f"Game Over - Hits: {practice_hits}"
            else:
                ll -= 1
                if ll == 0:
                    return "Left Player Wins"
                reset(-1)

        # pickup collision
        if pu:
            x,y,z=pu
            if x<bx<x+z and y<by<y+z:
                pua=random.choice(["speed","size"])
                # assign to the side that will next hit the ball (based on direction)
                activate="L" if bvx<0 else "R"
                pu_time=pygame.time.get_ticks()

                popup_text = f"{pua.upper()} POWER!"
                popup_alpha = 255
                popup_start = pygame.time.get_ticks()

                pu=None

        # deactivate after 10 seconds
        if pua and pu_time:
            if pygame.time.get_ticks() - pu_time > 10000:
                if pua=="size":
                    ps=160
                pua=None
                activate=None
                pu_time=None

        # fade popup
        if popup_alpha>0:
            elapsed = pygame.time.get_ticks() - popup_start
            popup_alpha = max(0, 255 - int(elapsed * 0.25))

        spawn()

        s.fill((30,30,30))
        # left paddle (draw only if not practice left-wall)
        if not practice:
            pygame.draw.rect(s,(255,255,255),(40,lp,20,ps))
        else:
            # draw left wall indicator
            pygame.draw.line(s,(100,100,100),(20,0),(20,h),4)

        # right paddle (player always)
        pygame.draw.rect(s,(255,255,255),(w-60,rp,20,ps))
        pygame.draw.circle(s,(255,255,255),(int(bx),int(by)),12)

        if pu:
            pygame.draw.rect(s,(0,255,0),(pu[0],pu[1],pu[2],pu[2]))

        # draw hearts / lives only when not practice
        if not practice:
            for i in range(ll):
                s.blit(heart,(50+i*40,h-60))
            for i in range(rl):
                s.blit(heart,(w-90-i*40,h-60))
        else:
       
            speed_text = font2.render(f"Ball speed: {abs(bvx)}", True, (200,200,200))
            s.blit(speed_text, (w-20-speed_text.get_width(), 20))

            # show hits score at bottom center
            hits_surf = font2.render(f"Hits: {practice_hits}", True, (200,200,200))
            s.blit(hits_surf, (w//2 - hits_surf.get_width()//2, h-40))

            

    
        if popup_alpha>0:
            surf = popup_font.render(popup_text, True, (255,255,0))
            surf.set_alpha(popup_alpha)
            s.blit(surf,(w//2 - surf.get_width()//2, 100))

        pygame.display.flip()
        clock.tick(60)

def end_screen(msg):
    button=pygame.Rect(w//2-150,h//2+50,300,80)
    while True:
        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN:
                if button.collidepoint(e.pos):
                    return

        s.fill((20,20,20))
        t=font.render(msg,True,(255,255,255))
        s.blit(t,(w//2-t.get_width()//2,h//2-100))
        pygame.draw.rect(s,(80,80,80),button)
        t2=font2.render("Play Again",True,(255,255,255))
        s.blit(t2,(button.x+button.width//2-t2.get_width()//2,
                   button.y+button.height//2-t2.get_height()//2))
        pygame.display.flip()
        clock.tick(60)

while True:
    mode = start_menu()
    result = game(mode)
    end_screen(result)
