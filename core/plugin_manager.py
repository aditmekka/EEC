class PluginManager:

    def __init__(self):
        self.modules = []

    def register(self, module):
        self.modules.append(module)

    def get_modules(self):
        return self.modules