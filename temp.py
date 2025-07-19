import random

import proxyscrape
def rotate_proxy():
    proxy = proxyscrape.proxy
    return random.choice(proxy)