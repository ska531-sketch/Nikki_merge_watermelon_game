import pymunk
import pygame
import random

pygame.init() #初始化
pygame.font.init()
my_font = pygame.font.SysFont("Arial", 20)#設定字大小
screen = pygame.display.set_mode((400, 600)) # 建立一個 400x600 的視窗
clock = pygame.time.Clock() #控制時間流動

#剪成球
def get_circular_surface(image):
    size = image.get_size()
    # 建立一個具有透明度的空畫布
    target_surf = pygame.Surface(size, pygame.SRCALPHA)
    
    # 在畫布上畫一個白色的圓
    pygame.draw.ellipse(target_surf, (255, 255, 255), (0, 0, size[0], size[1]))
    
    image_copy = image.copy().convert_alpha()
    target_surf.blit(image_copy, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    
    return target_surf

#設定球的圖片
raw_fruit_images = [
    pygame.image.load(r"暖暖_西瓜素材/photo_0.png"),
    pygame.image.load(r"暖暖_西瓜素材/photo_1.png"),
    pygame.image.load(r"暖暖_西瓜素材/photo_2.png"),
    pygame.image.load(r"暖暖_西瓜素材/photo_3.png"),
    pygame.image.load(r"暖暖_西瓜素材/photo_4.jpg"),
    pygame.image.load(r"暖暖_西瓜素材/photo_5.jpg"),
    pygame.image.load(r"暖暖_西瓜素材/photo_6.jpg"),
    pygame.image.load(r"暖暖_西瓜素材/photo_7.jpg"),
    pygame.image.load(r"暖暖_西瓜素材/photo_8.jpg"),
    pygame.image.load(r"暖暖_西瓜素材/photo_9.jpg"),
    pygame.image.load(r"暖暖_西瓜素材/photo_10.jpg")
]
fruit_images=[]
#封面與按鈕
front_photo=pygame.image.load(r"暖暖_西瓜素材/front.jpg")
front_photo= pygame.transform.scale(front_photo, (400, 600))
buttom_photo=pygame.image.load(r"暖暖_西瓜素材/buttom.png")
buttom_photo= pygame.transform.scale(buttom_photo, (100, 100))
buttom_rect = buttom_photo.get_rect(center=(200, 500))

for i in raw_fruit_images:
    fruit_images.append(get_circular_surface(i))

fruit_radii = [20, 28, 39,48,59,70,81,88,95,105,120]
#結算圖片
end_photo=pygame.image.load(r"暖暖_西瓜素材/暖暖結算.jpg").convert_alpha()
end_img = pygame.transform.scale(end_photo, (400, 600))
final_score_font = pygame.font.SysFont("Arial", 30, bold=True)
game_state = "PLAYING"

space = pymunk.Space()#物理空間
space.gravity = (0, 900)#重力

#設定球資訊
mass = 1
radius = 20
moment = pymunk.moment_for_circle(mass, 0, radius) #球轉動設定,(質量,內徑,半徑)
body = pymunk.Body(mass, moment) #球的數據
body.position = (175, 100) #球初始位置

#設定原始球的身體
shape = pymunk.Circle(body, radius) #外殼
shape.elasticity = 0.2 #球的彈性
space.add(body, shape) #放入宇宙
balls = []#準備籃子,收球
balls.append(shape)#收的是他
shape.fruit_level = 0 #原始等級是level 0
shape.collision_type=1

#設定地板
floor_body = space.static_body #預設的牆壁
# 在地板身體上畫一條「線段」碰撞區，座標從 (x1,y1) 到 (x2,y2)，厚度 5
floor_shape = pymunk.Segment(floor_body, (0, 580), (400, 580), 5)
floor_shape.elasticity = 0.5  # 地板也要有彈性，球才會跳起來
space.add(floor_shape)        # 把地板也放宇宙

# --- 設定左邊牆壁 ---
left_wall_shape = pymunk.Segment(floor_body, (0, 0), (0, 600), 5)
left_wall_shape.elasticity = 0
space.add(left_wall_shape)

# --- 設定右邊牆壁 ---
right_wall_shape = pymunk.Segment(floor_body, (400, 0), (400, 600), 5)
right_wall_shape.elasticity = 0
space.add(right_wall_shape)

#機率抽取
drop_pool = [0]*50+ [1]*40 +[2]*9 + [3]*1
next_level = random.choice(drop_pool)

#合成
def merge_fruit(s1,s2):
    mer_level = s1.fruit_level
    mer_pos = (s1.body.position + s2.body.position) / 2

    # 確保兩顆球都還在清單裡，避免重複合成
    if s1 in balls and s2 in balls:
        # A. 先從繪圖清單移除 (讓畫面立刻消失)
        balls.remove(s1)
        balls.remove(s2)

        # 從物理世界移除 (因為不在 callback 裡，直接移除是安全的)
        if s1 in space.shapes:
            space.remove(s1, s1.body)
        if s2 in space.shapes:
            space.remove(s2, s2.body)

        # 只要還沒到滿等，就生出新球
        if mer_level + 1 < len(fruit_images):
            # 新球的物理屬性
            mass = mer_level+1
            new_m = pymunk.moment_for_circle(mass, 0, fruit_radii[mer_level+1])
            new_b = pymunk.Body(mass, new_m)
            new_b.position = mer_pos
            
            new_s = pymunk.Circle(new_b, fruit_radii[mer_level+1])
            new_s.fruit_level = mer_level + 1
            new_s.elasticity = 0.2

            # 加入世界
            space.add(new_b, new_s)
            balls.append(new_s)
#game over
DEATH_LINE_Y = 120  # 設在畫面上方,y=150 的位置
over_line_timer = 5  # 紀錄超過界線的時間（秒

#score
score=0
score_font = pygame.font.SysFont("Arial", 20, bold=True)
#關掉遊戲 怕當機

is_start=False
running = True
while running:
    event_list = pygame.event.get()
    if is_start==False:
        screen.fill((255, 255, 255))
        screen.blit(front_photo,(0,0))
        screen.blit(buttom_photo,buttom_rect)
        for event in event_list:
            if event.type==pygame.MOUSEBUTTONDOWN:
                if buttom_rect.collidepoint(event.pos):
                    is_start=True
            if event.type == pygame.QUIT:
                    running = False

    elif is_start==True:   
        if game_state=="game over":
            screen.fill((255, 255, 255))
            screen.blit(end_img, (0, 0))
            final_text = final_score_font.render(f"FINAL SCORE: {score}", True, (255, 20, 147))
            # 文字置中公式：(畫布寬 - 文字寬)/2
            text_x = (400 - final_text.get_width()) / 2
            screen.blit(final_text, (text_x, 300)) # y 軸可以自訂高度
            for event in event_list:
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN: # 隨便點一下滑鼠
                    running = False # 讓迴圈結束，直接關掉

        
        elif game_state == "PLAYING":
            #物理計算
            dt=1.0/60.0# 設定每次計算的時間跨度
            space.step(dt)

            # 碰撞監視器
            to_merge = None
            n = len(balls)
            for i in range(n):
                s1 = balls[i]
                for j in range(i + 1, n):
                    s2 = balls[j]
                    # 等級一樣才檢查
                    if s1.fruit_level == s2.fruit_level:
                        # 先用 X 軸距離快速過濾
                        dx = abs(s1.body.position.x - s2.body.position.x)
                        r_sum = fruit_radii[s1.fruit_level] * 2.1 # 範圍稍微放大
            
                        if dx < r_sum:
                            # 如果 X 軸夠近，再算實際距離
                            dist = s1.body.position.get_distance(s2.body.position)
                            if dist < r_sum:
                                to_merge = (s1, s2)
                                break
                if to_merge: break # 抓到一對就趕快去合成

            # 3. 執行合成
            if to_merge:
                merge_fruit(to_merge[0], to_merge[1])
                add_scroe=to_merge[0].fruit_level
                score+=(add_scroe+1)*20-5
            
            #畫面(把數據變成畫面)
            screen.fill((255, 255, 255))

            # 偵測事件 (例如點擊關閉視窗)
            next_r = fruit_radii[next_level]
            next_img = pygame.transform.scale(fruit_images[next_level], (next_r * 2, next_r * 2))
            screen.blit(next_img, (175, 20))

            for event in event_list:
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    #取得滑鼠點擊的座標 (x, y)
                    mouse_pos = pygame.mouse.get_pos()
                    #機率設定,隨機等級
                    
                    current_level = next_level
                    current_radius = fruit_radii[current_level]#這一個
                    mass = current_level+1
                    # 複製原本的生球流程 # 算旋轉量
                    m = pymunk.moment_for_circle(mass, 0, current_radius)
                    # 建立數據中心 (Body)，位置設定在滑鼠點擊的地方
                    new_body = pymunk.Body(mass, m)
                    new_body.position = (mouse_pos[0], 100) # 關滑鼠在哪，球就在哪出生
                    
                    # 建立外殼 (Shape)
                    new_shape = pymunk.Circle(new_body, current_radius)
                    new_shape.elasticity = 0.2
                    new_shape.fruit_level = current_level
                    
                    # 3. 放入物理宇宙並塞進籃子
                    space.add(new_body, new_shape)
                    balls.append(new_shape) # 只要進了籃子，繪圖區的 for 迴圈就會自動畫它
                    next_level = random.choice(drop_pool)
                    score+=(current_level+1)*10


            #畫地板
            pygame.draw.line(screen, (0, 0, 0), (0, 580), (400, 580), 5)
        
            #畫牆壁
            pygame.draw.line(screen, (0, 0, 0), (0, 0), (0, 600), 5) #左牆壁
            pygame.draw.line(screen, (0, 0, 0), (400, 0), (400, 600), 5)
            
            #畫線
            line_color = (255, 99, 71)
            pygame.draw.line(screen, line_color, (0, 120), (400, 120), 3)

            #計算分數
            score_surface = score_font.render(f"SCORE: {score}", True, (255, 215, 0))
            # 貼在左上角 (240, 20) 的位置
            screen.blit(score_surface, (240, 20))

            #畫球
            for b in balls:
                pos_x, pos_y = b.body.position
                level = b.fruit_level
                r = b.radius

                img = pygame.transform.scale(fruit_images[level], (int(r*2), int(r*2)))
                screen.blit(img, (pos_x - r, pos_y - r))

            any_ball_over = False

            for b in balls:
                #球頂
                if (b.body.position.y - b.radius) < DEATH_LINE_Y:
                    # 注意：要排除掉「剛出生還在滑鼠位置」的球
                    # 假設滑鼠放球的高度是 100，我們只檢查已經掉下去一段距離的球
                    if b.body.position.y > 105: 
                        any_ball_over = True
                        break

            # --- 計時 ---
            if any_ball_over:
                over_line_timer += dt  # dt 是 1/30 秒
            else:
                over_line_timer = 0  # 如果球掉下去了，計時器歸零

            if over_line_timer>1:
                time_left = round(5 - over_line_timer, 1)
                text_surface = my_font.render(f"DANGER: {max(0, time_left)}s", True, (255, 0, 0))
                screen.blit(text_surface, (0, 20))

            #game over running
            if over_line_timer >= 5:
                game_state="game over" # 或者跳到結束畫面

                
    pygame.display.flip() # 翻頁顯示
    clock.tick(60)        # 維持 

pygame.quit()



