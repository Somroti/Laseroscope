from pypresence import Presence, PyPresenceException

class RPC:
    """ Discord RPC
    S'initialise avec le statut dans l'éditeur
    Se ferme avec self.close
    S'update avec self.update
    """
    def __init__(self): # RPC par défaut
        self.app_id = "1562417423582494730"
        self.rpc = Presence(self.app_id)

        self.details = "Joue à Laser Arcade en Dev !"
        self.state = "Dans l'éditeur"
        self.buttons = [{"label": "Rejoins le Discord !", "url": "https://discord.gg/qg3JYXRdvQ"}]

        try:
            self.rpc.connect()

            self.rpc.update(
                details=self.details,
                state=self.state,
                buttons=self.buttons
            )
            self.is_connected = True
        except PyPresenceException:
            self.is_connected = False

    def close(self):
        """ Fermer Discord RPC proprement"""
        if self.is_connected:
            self.rpc.close()

    def update(self):
        """ Met à jour RPC avec les nouvelles variables, donc changer les variables AVANT d'update """
        if self.is_connected:
            try:
                self.rpc.update(
                    details=self.details,
                    state=self.state,
                    buttons=self.buttons
                )
            except PyPresenceException:
                pass