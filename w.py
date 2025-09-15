import pygame             # کتابخانه اصلی ساخت بازی دوبعدی (برای گرافیک، صدا، تعامل کاربر و غیره)
import random             # برای ایجاد اعداد تصادفی، مثل مکان دشمن‌ها
import numpy as np        # کتابخانه ریاضی برای تولید موج صوتی سفارشی (صداهای ساده مثل بوق تیر)
import os                 # برای بررسی وجود فایل و خواندن/نوشتن فایل رکورد (high score)

# مقداردهی اولیه به ماژول pygame (برای فعال‌سازی زیرسیستم‌های داخلی مانند صدا و گرافیک)
pygame.init()

# تعریف ابعاد پنجره بازی
WIDTH, HEIGHT = 480, 640

# ساخت یک پنجره بازی با اندازه مشخص شده
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# تنظیم عنوان پنجره بازی
pygame.display.set_caption("Airplane Shooting Game")

# ساخت یک فونت پیش‌فرض برای نوشتن متن روی صفحه بازی
font = pygame.font.SysFont(None, 36)

# تعریف اندازه‌ تصویر هواپیمای بازیکن، دشمن و موشک دشمن
PLAYER_SIZE = (50, 50)
ENEMY_SIZE = (50, 50)
MISSILE_SIZE = (20, 40)

# بارگذاری تصویر پس‌زمینه و مقیاس‌دهی آن به اندازه کامل صفحه
background_img = pygame.transform.scale(pygame.image.load("background.jpg"), (WIDTH, HEIGHT))

# بارگذاری و تغییر اندازه تصویر بازیکن
player_img = pygame.transform.scale(pygame.image.load("player.png"), PLAYER_SIZE)

# بارگذاری و تغییر اندازه تصویر دشمن
enemy_img = pygame.transform.scale(pygame.image.load("enemy.png"), ENEMY_SIZE)

# بارگذاری و تغییر اندازه تصویر موشک دشمن
missile_img = pygame.transform.scale(pygame.image.load("enemy_missile.png"), MISSILE_SIZE)

# بارگذاری و پخش موسیقی پس‌زمینه (پخش در حالت loop با مقدار -1)
pygame.mixer.music.load("bg_music.ogg")
pygame.mixer.music.play(-1)

# تابعی برای تولید یک صدای ساده به صورت موج سینوسی برای شلیک گلوله
def generate_shoot_sound(frequency=700, duration_ms=100, volume=0.5):
    pygame.mixer.init()  # مقداردهی اولیه سیستم صوتی
    sample_rate = 44100  # نرخ نمونه‌برداری (تعداد نمونه در هر ثانیه)
    n_samples = int(sample_rate * duration_ms / 1000)  # محاسبه تعداد نمونه‌ها بر اساس مدت زمان
    t = np.linspace(0, duration_ms / 1000, n_samples, False)  # ایجاد بردار زمانی
    waveform = np.sin(2 * np.pi * frequency * t)  # تولید موج سینوسی (صوت)
    waveform_integers = np.int16(waveform * volume * 32767)  # مقیاس‌دهی به داده صوتی برای فرمت 16 بیتی

    # تبدیل صدا به استریو (دو کاناله) با کپی کردن کانال چپ روی راست
    stereo_waveform = np.column_stack((waveform_integers, waveform_integers))

    # ساخت شیء صوتی قابل پخش در pygame
    sound = pygame.sndarray.make_sound(stereo_waveform)
    return sound

# تابعی برای تولید صدای ستاره (که متفاوت از صدای گلوله است)
def generate_star_sound():
    return generate_shoot_sound(frequency=400, duration_ms=200, volume=0.7)

# تولید صدای گلوله و ستاره برای استفاده در طول بازی
shoot_sound = generate_shoot_sound()
star_sound = generate_star_sound()

# مسیر فایل رکورد بیشینه (برای ذخیره امتیاز بالا)
HIGH_SCORE_FILE = "highscore.txt"

# تابع برای خواندن رکورد بیشینه از فایل (در صورت وجود فایل)
def load_high_score():
    if os.path.exists(HIGH_SCORE_FILE):  # بررسی وجود فایل
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read())  # خواندن عدد و تبدیل آن به int
    return 0  # اگر فایل نبود، مقدار اولیه ۰ بازگردانده می‌شود

# تابع برای ذخیره رکورد جدید در فایل
def save_high_score(score):
    with open(HIGH_SCORE_FILE, "w") as f:
        f.write(str(score))  # نوشتن مقدار رکورد به صورت رشته

# تعریف کلاس بازیکن (هواپیمای کنترل‌شده توسط کاربر)
class Player:
    def __init__(self):
        self.image = player_img  # تصویر بازیکن
        self.rect = self.image.get_rect()  # گرفتن موقعیت/اندازه مستطیل تصویر
        self.rect.centerx = WIDTH // 2  # قرار دادن بازیکن در مرکز افقی صفحه
        self.rect.bottom = HEIGHT - 10  # پایین صفحه با کمی فاصله
        self.speed = 5  # سرعت حرکت بازیکن
        self.lives = 3  # تعداد جان‌های بازیکن

    # تابع حرکت دادن بازیکن با کلیدهای جهت‌دار
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed  # حرکت به چپ
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += self.speed  # حرکت به راست

    # رسم بازیکن روی صفحه
    def draw(self, surface):
        surface.blit(self.image, self.rect)

# کلاس دشمن که می‌تواند موشک هم شلیک کند
class Enemy:
    def __init__(self, is_missile=False):
        self.is_missile = is_missile  # آیا این دشمن فقط یک موشک است یا نه
        self.image = missile_img if is_missile else enemy_img  # انتخاب تصویر مناسب
        self.rect = self.image.get_rect()  # گرفتن مستطیل تصویر
        self.reset()  # قرار دادن دشمن در موقعیت اولیه تصادفی
        self.speed = 3 + random.random() * 2  # سرعت تصادفی بین 3 تا 5
        self.missiles = []  # لیست موشک‌هایی که شلیک شده‌اند

    # قرار دادن دشمن در موقعیت جدید بالای صفحه
    def reset(self):
        max_x = max(0, WIDTH - self.rect.width)
        self.rect.x = random.randint(0, max_x)
        self.rect.y = random.randint(-150, -40)  # بالاتر از صفحه ظاهر می‌شود

    # بروزرسانی موقعیت دشمن و احتمال شلیک موشک در مراحل بالا
    def update(self):
        self.rect.y += self.speed  # حرکت به پایین
        if self.rect.top > HEIGHT:
            self.reset()  # وقتی از پایین خارج شد، دوباره ظاهر شود
        if not self.is_missile and level >= 3:
            if random.random() < 0.01:  # احتمال شلیک موشک (۱٪)
                missile = EnemyMissile(self.rect.centerx, self.rect.bottom)
                self.missiles.append(missile)
        for m in self.missiles[:]:  # بروزرسانی هر موشک دشمن
            m.update()
            if m.off_screen():
                self.missiles.remove(m)

    # رسم دشمن و موشک‌های او
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        for m in self.missiles:
            m.draw(surface)

# کلاس گلوله بازیکن
class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 2, y, 4, 10)  # یک مستطیل باریک برای نمایش گلوله
        self.speed = 10

    def update(self):
        self.rect.y -= self.speed  # حرکت گلوله به بالا

    def off_screen(self):
        return self.rect.bottom < 0  # بررسی اینکه آیا گلوله از بالای صفحه خارج شده یا نه

    def draw(self, surface):
        pygame.draw.rect(surface, (255, 0, 0), self.rect)  # رسم گلوله با رنگ قرمز

# کلاس موشک‌هایی که دشمن در مرحله‌های بالا شلیک می‌کند
class EnemyMissile:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 2, y, 4, 10)
        self.speed = 5

    def update(self):
        self.rect.y += self.speed  # حرکت رو به پایین

    def off_screen(self):
        return self.rect.top > HEIGHT  # بررسی اینکه از پایین صفحه خارج شده یا نه

    def draw(self, surface):
        pygame.draw.rect(surface, (255, 255, 0), self.rect)  # رسم موشک با رنگ زرد

# کلاس ستاره (آیتم اضافه برای دریافت جان اضافه)
class Star:
    def __init__(self):
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)  # سطح شفاف
        pygame.draw.polygon(self.image, (255, 255, 0), [(15,0),(18,10),(30,10),(20,18),(24,30),(15,23),(6,30),(10,18),(0,10),(12,10)])
        self.rect = self.image.get_rect(center=(random.randint(50, WIDTH-50), -30))
        self.speed = 2
        self.angle = 0

    def update(self):
        self.rect.y += self.speed  # حرکت ستاره به پایین
        self.angle = (self.angle + 5) % 360  # چرخش ستاره
        self.rotated_image = pygame.transform.rotate(self.image, self.angle)  # تصویر چرخیده
        self.rotated_rect = self.rotated_image.get_rect(center=self.rect.center)

    def draw(self, surface):
        surface.blit(self.rotated_image, self.rotated_rect)  # رسم ستاره چرخان

    def off_screen(self):
        return self.rect.top > HEIGHT  # بررسی خروج از صفحه

# تابعی برای رسم متن در مرکز صفحه
def draw_text_center(text, size, color, y):
    font_local = pygame.font.SysFont(None, size)
    render = font_local.render(text, True, color)
    screen.blit(render, (WIDTH // 2 - render.get_width() // 2, y))

# تابعی برای بازنشانی کامل بازی (شروع مجدد)
def reset_game():
    global player, enemies, bullets, score, level, last_level_up, game_over, star, star_active, level_message_timer
    player = Player()  # ایجاد بازیکن جدید
    enemies = [Enemy() for _ in range(3)]  # ایجاد لیستی از دشمنان
    bullets = []  # لیست خالی گلوله‌ها
    score = 0  # امتیاز شروع
    level = 1
    last_level_up = pygame.time.get_ticks()  # زمان آخرین افزایش سطح
    game_over = False
    star = None
    star_active = False
    level_message_timer = 0

# متغیرهایی برای حرکت پس‌زمینه
bg_y1 = 0
bg_y2 = -HEIGHT
bg_speed = 3

# متغیرهایی برای مدیریت حالت‌های مختلف بازی
menu = True                 # نمایش منوی اصلی
countdown_active = False   # شمارش معکوس شروع بازی
countdown_start_time = 0
countdown_duration = 3000  # مدت شمارش معکوس (۳ ثانیه)

game_started = False
game_over_screen = False

# بارگذاری رکورد بیشینه ذخیره‌شده از فایل
high_score = load_high_score()

# ایجاد یک تایمر برای کنترل فریم‌های بازی
clock = pygame.time.Clock()

# متغیرهای بازی اولیه تعریف نشده تا بازی قبل از شمارش معکوس شروع نشود
running = True  # متغیری برای کنترل ادامه داشتن حلقه اصلی بازی

while running:
    dt = clock.tick(60)  # کنترل نرخ فریم روی 60 فریم در ثانیه (و برگرداندن مدت زمان بین فریم‌ها)

    current_time = pygame.time.get_ticks()  # دریافت زمان جاری بازی بر حسب میلی‌ثانیه از زمان شروع

    # پردازش رویدادهای کاربر (فشار کلیدها، بستن پنجره و ...)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False  # بستن پنجره => خروج از حلقه و پایان بازی
        if event.type == pygame.KEYDOWN:
            # اگر در منو هستیم و هنوز شمارش معکوس شروع نشده:
            if menu and not countdown_active:
                if event.key == pygame.K_SPACE:
                    # شروع شمارش معکوس وقتی کاربر اسپیس می‌زند
                    countdown_active = True
                    countdown_start_time = pygame.time.get_ticks()

            # اگر بازی تمام شده و کاربر کلید R را زده باشد => ریست بازی
            elif game_over_screen:
                if event.key == pygame.K_r:
                    menu = True
                    countdown_active = False
                    game_over_screen = False
                    game_started = False

    screen.fill((0, 0, 0))  # پاک کردن صفحه با رنگ سیاه قبل از رسم عناصر جدید

    # حالت منو (قبل از شروع بازی)
    if menu:
        if countdown_active:
            # محاسبه مدت زمان سپری‌شده از شروع شمارش معکوس
            elapsed = current_time - countdown_start_time
            remaining = countdown_duration - elapsed

            if remaining > 0:
                countdown_number = str(1 + remaining // 1000)  # محاسبه شماره شمارش (۳ → ۲ → ۱)
                draw_text_center(countdown_number, 72, (255, 255, 0), HEIGHT // 2)
            else:
                # شمارش تمام شد => شروع بازی واقعی
                countdown_active = False
                menu = False
                game_started = True
                reset_game()
        else:
            draw_text_center("Airplane Shooting Game", 48, (255, 255, 255), HEIGHT // 3)
            draw_text_center("Press SPACE to Start", 36, (255, 255, 0), HEIGHT // 2)

        pygame.display.flip()  # به‌روزرسانی صفحه
        continue  # بازگشت به ابتدای حلقه

    # اگر بازی هنوز شروع نشده (بعد از منو ولی قبل از شروع رسمی)
    if not game_started:
        pygame.display.flip()
        continue

    # اجرای منطق بازی در صورتی که بازیکن زنده باشد
    if not game_over and game_started:
        keys = pygame.key.get_pressed()  # بررسی کلیدهای فشرده‌شده
        player.move(keys)  # حرکت دادن بازیکن

        # شلیک گلوله با SPACE
        if keys[pygame.K_SPACE]:
            # فاصله‌ی زمانی بین گلوله‌ها (حداقل ۲۰ پیکسل)
            if len(bullets) == 0 or bullets[-1].rect.bottom < player.rect.top - 20:
                bullets.append(Bullet(player.rect.centerx, player.rect.top))  # ساخت گلوله
                shoot_sound.play()  # پخش صدای تیر

        # بروزرسانی موقعیت هر گلوله
        for bullet in bullets[:]:
            bullet.update()
            if bullet.off_screen():
                bullets.remove(bullet)

        # بروزرسانی دشمن‌ها
        for enemy in enemies:
            enemy.update()

        # بررسی برخورد گلوله‌ها با دشمن‌ها
        for bullet in bullets[:]:
            for enemy in enemies[:]:
                if bullet.rect.colliderect(enemy.rect):  # برخورد
                    bullets.remove(bullet)
                    enemy.reset()
                    score += 10
                    break

        # بررسی برخورد دشمن‌ها یا موشک‌هایشان با بازیکن
        for enemy in enemies:
            if enemy.rect.colliderect(player.rect):  # برخورد مستقیم با دشمن
                player.lives -= 1
                enemy.reset()
            for m in enemy.missiles:  # بررسی موشک‌های دشمن
                if m.rect.colliderect(player.rect):
                    player.lives -= 1
                    enemy.missiles.remove(m)

        # افزایش مرحله هر ۵ ثانیه
        if current_time - last_level_up > 5000:
            level += 1
            level_message_timer = current_time
            last_level_up = current_time

            if level % 2 == 0:  # در مراحل زوج، ستاره ظاهر می‌شود
                star = Star()
                star_active = True

            # افزودن دشمن‌های جدید یا دارای موشک
            if level == 2:
                enemies.append(Enemy(is_missile=True))
            elif level == 3:
                enemies.append(Enemy())

            # افزایش سرعت همه دشمن‌ها
            for enemy in enemies:
                enemy.speed += 0.5

        # مدیریت ستاره
        if star_active and star:
            star.update()
            if star.rect.colliderect(player.rect):  # جمع‌آوری ستاره توسط بازیکن
                player.lives += 1
                star_sound.play()
                star = None
                star_active = False
            elif star.off_screen():  # ناپدید شدن ستاره بدون جمع‌آوری
                star = None
                star_active = False

        # بررسی پایان بازی
        if player.lives <= 0:
            game_over = True
            game_over_screen = True
            if score > high_score:
                high_score = score
                save_high_score(score)

    # حرکت پس‌زمینه برای ایجاد حس حرکت
    bg_y1 += bg_speed
    bg_y2 += bg_speed
    if bg_y1 >= HEIGHT:
        bg_y1 = bg_y2 - HEIGHT
    if bg_y2 >= HEIGHT:
        bg_y2 = bg_y1 - HEIGHT

    # رسم پس‌زمینه
    screen.blit(background_img, (0, bg_y1))
    screen.blit(background_img, (0, bg_y2))

    # رسم همه عناصر بازی (در حالت فعال بودن بازی)
    if game_started:
        player.draw(screen)  # رسم بازیکن
        for enemy in enemies:
            enemy.draw(screen)
        for bullet in bullets:
            bullet.draw(screen)
        if star_active and star:
            star.draw(screen)

        # نمایش امتیاز، جان و مرحله در گوشه صفحه
        screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (10, 10))
        screen.blit(font.render(f"Lives: {player.lives}", True, (255, 0, 0)), (10, 50))
        screen.blit(font.render(f"Level: {level}", True, (0, 255, 255)), (10, 90))

        # پیام کوتاه برای نمایش شماره مرحله به مدت ۲ ثانیه
        if current_time - level_message_timer < 2000:
            draw_text_center(f"Level {level}!", 48, (255, 255, 0), 20)

    # صفحه‌ی پایان بازی
    if game_over_screen:
        draw_text_center("Game Over!", 64, (255, 0, 0), HEIGHT // 2 - 40)
        draw_text_center(f"High Score: {high_score}", 36, (255, 255, 255), HEIGHT // 2 + 20)
        draw_text_center("Press R to Restart", 30, (255, 255, 255), HEIGHT // 2 + 60)

    pygame.display.flip()  # به‌روزرسانی نهایی صفحه (رندر کردن)

pygame.quit()  # خروج تمیز از بازی و آزادسازی منابع
