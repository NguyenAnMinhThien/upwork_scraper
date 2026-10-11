import random

import proxyscrape2
def rotate_proxy():
    proxy = proxyscrape.proxy
    return random.choice(proxy)