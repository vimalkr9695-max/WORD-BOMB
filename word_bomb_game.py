import pygame, sys, random, time, math

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("💣 Word Bomb Challenge 💥")

font = pygame.font.Font(None, 64)
small_font = pygame.font.Font(None, 40)
clock = pygame.time.Clock()
pygame.mixer.init()

# --- Sound Generators ---
def generate_beep(frequency=1000, duration=0.1, volume=0.4):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = bytearray()
    for i in range(n_samples):
        val = int(127 * math.sin(2 * math.pi * frequency * i / sample_rate))
        buf += (val + 128).to_bytes(1, "little") * 2
    sound = pygame.mixer.Sound(buffer=bytes(buf))
    sound.set_volume(volume)
    return sound

tick = generate_beep(900, 0.1, 0.3)
defuse_sound = generate_beep(600, 0.3, 0.5)
boom_sound = generate_beep(100, 0.8, 0.8)

used_words = set()

# --- 100 words per category ---
categories = {
    "fruit": [
        "apple","mango","banana","grape","orange","melon","pear","peach","plum","pineapple",
        "papaya","cherry","strawberry","blueberry","blackberry","kiwi","watermelon","fig","guava",
        "apricot","pomegranate","coconut","lime","lemon","tangerine","raspberry","cranberry",
        "jackfruit","lychee","date","avocado","nectarine","passionfruit","mulberry","olive",
        "custardapple","dragonfruit","starfruit","soursop","persimmon","quince","durian",
        "mangosteen","sapodilla","santol","bilimbi","breadfruit","jabuticaba","gooseberry",
        "tamarind","miraclefruit","pluot","longan","pomelo","mandarin","jujube","grapefruit",
        "marionberry","boysenberry","salak","feijoa","elderberry","huckleberry","currant",
        "sugarapple","ackee","cempedak","langsat","mamey","medlar","noni","plantain","rambutan",
        "roseapple","safou","surinamcherry","ugli","yumberry","ziziphus","acerola","blackcurrant",
        "barberry","soursop","damson","loquat","tamarillo","whitecurrant","blackmulberry","persimmon",
        "cantaloupe","honeydew","cherimoya","sweetsop","pitaya","ambarella","breadnut","camu"
    ],
    "color": [
        "red","blue","green","yellow","purple","orange","black","white","pink","brown","gray",
        "violet","indigo","cyan","magenta","beige","maroon","navy","teal","gold","silver","bronze",
        "ivory","peach","mint","cream","coral","plum","charcoal","crimson","amber","emerald",
        "sapphire","ruby","lime","aqua","mustard","coffee","rose","chocolate","orchid","salmon",
        "tan","khaki","azure","periwinkle","mauve","cerulean","burgundy","lavender","copper",
        "smokyblack","sand","alabaster","apricot","babyblue","brick","canary","champagne","cinnamon",
        "denim","eggshell","fuchsia","ginger","honey","jetblack","lilac","mintgreen","navyblue",
        "olivegreen","onyx","pastelpink","pearl","raspberry","rubyred","scarlet","seagreen","sepia",
        "skyblue","slategray","snow","steelblue","sunset","terracotta","turquoise","ultramarine",
        "vermilion","wine","zinc","zucchini","desert","sandstone","ivorywhite","peacockblue"
    ],
    "animal": [
        "cat","dog","lion","tiger","elephant","zebra","monkey","giraffe","rabbit","bear","wolf",
        "fox","horse","deer","camel","goat","cow","sheep","buffalo","leopard","cheetah","panther",
        "kangaroo","panda","snake","frog","pig","donkey","duck","fish","owl","eagle","sparrow",
        "peacock","parrot","crow","pigeon","hen","rooster","goose","swan","penguin","seal","dolphin",
        "whale","shark","jellyfish","octopus","lobster","crab","turtle","rat","mouse","bat","moose",
        "antelope","reindeer","otter","badger","weasel","raccoon","hippopotamus","rhinoceros",
        "alligator","crocodile","hedgehog","hamster","porcupine","chameleon","iguana","toad",
        "buffalo","cougar","lynx","beaver","armadillo","platypus","lemur","vulture","falcon",
        "magpie","stork","heron","flamingo","ostrich","emu","turkey","pheasant","woodpecker","koala",
        "sloth","orangutan","chimpanzee","baboon","hyena","meerkat","jackal","boar","ox"
    ],
    "country": [
        "Afghanistan","Albania","Algeria","Andorra","Angola","Antigua","Argentina","Armenia","Australia","Austria",
        "Azerbaijan","Bahamas","Bahrain","Bangladesh","Barbados","Belarus","Belgium","Belize","Benin","Bhutan",
        "Bolivia","Bosnia","Botswana","Brazil","Brunei","Bulgaria","Burkina","Burundi","Cambodia","Cameroon",
        "Canada","Chad","Chile","China","Colombia","Comoros","Congo","Croatia","Cuba","Cyprus",
        "Czechia","Denmark","Djibouti","Dominica","Ecuador","Egypt","El Salvador","Equatorial Guinea","Eritrea","Estonia",
        "Eswatini","Ethiopia","Fiji","Finland","France","Gabon","Gambia","Georgia","Germany","Ghana",
        "Greece","Grenada","Guatemala","Guinea","Guinea-Bissau","Guyana","Haiti","Honduras","Hungary","Iceland",
        "India","Indonesia","Iran","Iraq","Ireland","Israel","Italy","Jamaica","Japan","Jordan",
        "Kazakhstan","Kenya","Kiribati","Kuwait","Kyrgyzstan","Laos","Latvia","Lebanon","Lesotho","Liberia",
        "Libya","Liechtenstein","Lithuania","Luxembourg","Madagascar","Malawi","Malaysia","Maldives","Mali","Malta"
    ]
}

def draw_bomb_with_timer(time_left):
    pygame.draw.circle(screen, (20, 20, 20), (WIDTH//2, HEIGHT//2 + 60), 100)
    pygame.draw.circle(screen, (0, 0, 0), (WIDTH//2, HEIGHT//2 + 60), 100, 5)
    timer_text = font.render(str(int(time_left)), True, (255, 255, 255))
    screen.blit(timer_text, timer_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 60)))

def message(text, color, y_offset=0, glow=False):
    render = font.render(text, True, color)
    rect = render.get_rect(center=(WIDTH//2, HEIGHT//2 + y_offset))
    if glow:
        for size in range(4, 12, 2):
            glow_surf = font.render(text, True, (color[0], color[1]//2, color[2]//2))
            glow_rect = glow_surf.get_rect(center=rect.center)
            screen.blit(glow_surf, glow_rect)
    screen.blit(render, rect)

def main():
    global used_words
    running = True
    category = random.choice(list(categories.keys()))
    word = random.choice(categories[category])
    hint_letter = word[0].upper()
    input_text = ""
    start_time = time.time()
    game_over = False
    win = False
    last_tick = 10
    ticking = True

    while running:
        screen.fill((5, 5, 20))
        elapsed = time.time() - start_time
        remaining = max(0, 10 - elapsed)

        if ticking and int(remaining) != last_tick:
            last_tick = int(remaining)
            tick.play()

        if not game_over:
            message(f"Hint: {category.title()}   |   Letter: {hint_letter}", (0, 255, 255), -220)
            draw_bomb_with_timer(remaining)
            text_surface = small_font.render(input_text, True, (255, 255, 255))
            screen.blit(text_surface, text_surface.get_rect(center=(WIDTH//2, HEIGHT//2 + 220)))
            pygame.draw.rect(screen, (255, 255, 255), (WIDTH//2 - 200, HEIGHT//2 + 240, 400, 5))

        if remaining <= 0 and not game_over:
            ticking = False
            boom_sound.play()
            game_over = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if not game_over:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]
                    elif event.key == pygame.K_RETURN:
                        if len(input_text) >= 3:
                            word_lower = input_text.lower()
                            category_words_lower = [w.lower() for w in categories[category]]
                            if (word_lower.startswith(hint_letter.lower()) and
                                word_lower in category_words_lower and
                                word_lower not in used_words):
                                win = True
                                ticking = False
                                defuse_sound.play()
                                used_words.add(word_lower)
                            else:
                                ticking = False
                                boom_sound.play()
                            game_over = True
                    elif len(input_text) < 15:
                        input_text += event.unicode
            else:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    main()

        if game_over:
            if win:
                screen.fill((10, 50, 10))
                message("💡 DEFUSED! 💥", (0, 255, 0), glow=True)
                message("Press SPACE to Restart", (255, 255, 255), 100)
            else:
                screen.fill((255, 255, 0))
                message("💥 BOOM! 💣", (255, 0, 0), glow=True)
                message("Press SPACE to Restart", (0, 0, 0), 100)

        pygame.display.flip()
        clock.tick(60)

main()
