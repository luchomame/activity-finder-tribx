class Color:
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    RESET = '\033[0m'  # Resets the color to default

    @classmethod
    def apply(cls, text, color_code):
        return f"{color_code}{text}{cls.RESET}"

    @classmethod
    def red(cls, text):
        return cls.apply(text, cls.RED)

    @classmethod
    def green(cls, text):
        return cls.apply(text, cls.GREEN)

    @classmethod
    def yellow(cls, text):
        return cls.apply(text, cls.YELLOW)

    @classmethod
    def blue(cls, text):
        return cls.apply(text, cls.BLUE)
    

# s = { "a" : 23} 
# print(Color.red(s))
# print(Color.green('This text is green!'))
# print(Color.yellow('This text is yellow!'))
# print(Color.blue('This text is blue!'))