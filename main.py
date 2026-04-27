import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import pygame

SW, SH = 720, 1280
FPS    = 60


def main():
    pygame.init()
    screen = pygame.display.set_mode((SW, SH))
    pygame.display.set_caption("그랜드 캐니벌")
    clock = pygame.time.Clock()

    from ui.main_menu import MainMenuScreen
    current = MainMenuScreen(screen)

    while True:
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        result = current.handle(events)
        if result is not None:
            current = result

        current.draw()
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
