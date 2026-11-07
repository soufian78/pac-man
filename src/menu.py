from .renderer import WINDOW_PX, BACKGROUND, TEXT_COLOR

class Menu:
    """
    Render the game's menu using Pygame.
    """
    def __init__(self) -> None:

def main() -> None:
    """Run the menu in a standalone window."""
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    menu = Menu(screen)
    menu.run()
    pygame.quit()

if __name__ == "__main__":
    main()
