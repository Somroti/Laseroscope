""" Le perso qui te parle dans le jeu """

from pygame.image import load
from pygame.transform import flip
from pygame.typing import ColorLike, FileLike
from objects.misc import to_absolute_path, screen
from objects.button import UI, Text

class Guy(UI):
    """ Personnage """
    def __init__(self, coord: tuple[float,float], size: tuple) -> None:
        self.state = "normal"

        self.paths = {
            "normal": "assets/textures/guy.png",
            "normal_speaking":  "assets/textures/guy_speaking.png",
            "horror": "assets/textures/guy_horror.png",
            "horror_speaking": "assets/textures/guy_horror_speaking.png"
        }

        self.images = {}
        for state, path in self.paths.items():
            self.images[state] = load(to_absolute_path(path))

        super().__init__(coord, "assets/textures/guy.png", size)

        self.layer = 1000
        self.hidden = True
        self.is_speaking = False
        self.was_speaking = False
        self.speaking_left = ""
        self.speaking_time_left = 0
        self.actual_line = 0
        self.internal_clock = 0
        self.queue = []

    def update_clock(self):
        """ Ajoute 1 à l'horloge interne de guy """
        self.internal_clock += 1
        if self.internal_clock >= 40:
            self.internal_clock = 0

        if self.is_speaking:
            if len(self.speaking_left) != 0 and self.speaking_time_left % 5 == 0:
                for t in screen.text_list:
                    if t.id == self.actual_line + 1000:
                        t.update_text(t.text+self.speaking_left[0])
                        self.speaking_left = self.speaking_left[1:]
                        if len(t.text) + 1 > 30:
                            self.actual_line += 1

        if self.speaking_time_left != 0:
            self.speaking_time_left -= 1

        if self.speaking_time_left == 0:
            self.is_speaking = False

    def update_surface(self) -> None:
        """ Met à jour les surfaces en mémoire """
        self.surfaces = {}
        for state, image in self.images.items():
            self.surfaces[state] = screen.get_surface((self.a, self.b), image, self.direction, antialiasing=self.antialiased)

    def add_to_queue(self, text: str, color: ColorLike = "black", state: str = "normal", font: FileLike = "assets/fonts/JetBrainsMono-Regular.ttf") -> None:
        """ Ajoute des paroles à la queue de dialogue """
        if not self.was_speaking:
            self.say(text, color, state, font)
        else:
            self.queue.append({"text": text, "color": color, "state": state, "font": font})
            

    def say(self, text: str, color: ColorLike = "black", state: str = "normal", font: FileLike = "assets/fonts/JetBrainsMono-Regular.ttf") -> None:
        """ Le perso parle """
        self.state = state
        self.hidden = False
        self.is_speaking = True
        self.was_speaking = True
        self.speaking_left = text
        self.speaking_time_left = len(text) * 5
        self.actual_line = 0

        text_number = 0
        do_ui_exist = False
        for t in screen.text_list:
            if t.id in range(1000,1007):
                text_number += 1
                t.hidden = False
                t.update_text("", color, new_font = font)
        for ui in screen.ui_list:
            if ui.id == 1000:
                ui.hidden = False
                do_ui_exist = True

        while text_number != 7:
            screen.text_list.append(Text((1238,860+((text_number-1)*20)), "", 20, color, id=1000+text_number, font_path=font, layer=1001))
            text_number += 1
        if not do_ui_exist:
            screen.ui_list.append(UI((self.x, self.y + (self.a / 2.35)), "assets/textures/image.png", (400, 200), id=1000, layer=1001))

    def skip_speaking(self) -> None:
        """ Passe le dialogue """
        self.is_speaking = False
        self.speaking_time_left = 0
        while len(self.speaking_left) != 0:
            for t in screen.text_list:
                if t.id == self.actual_line + 1000:
                    t.update_text(t.text+self.speaking_left[0])
                    self.speaking_left = self.speaking_left[1:]
                    if len(t.text) + 1 > 30:
                        self.actual_line += 1

    def pass_to_next_speaking(self) -> bool:
        """ Passe aux prochaines paroles si elles existent"""
        if len(self.queue) != 0:
            text = self.queue[0]["text"]
            color = self.queue[0]["color"]
            state = self.queue[0]["state"]
            font = self.queue[0]["font"]
            self.queue = self.queue[1:]
            self.say(text, color, state, font)
            return True

        self.hidden = True
        for ui in screen.ui_list:
            if ui.id == 1000:
                ui.hidden = True
        for t in screen.text_list:
            if t.id in range(1000,1007):
                t.hidden = True
        self.was_speaking = False
        return False


    def draw(self) -> None:
        """ Se dessine """
        if not self.is_speaking:
            self.surface = self.surfaces[self.state]
        else:
            if 0 <= self.internal_clock < 10 or 20 <= self.internal_clock < 30:
                self.surface = self.surfaces[self.state]
            elif 10 <= self.internal_clock < 20:
                self.surface = self.surfaces[self.state + "_speaking"]
            elif 30 <= self.internal_clock < 40:
                self.surface = flip(self.surfaces[self.state + "_speaking"], True, False)
        super().draw()
