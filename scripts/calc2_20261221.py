# -*- coding: utf-8 -*-
XAU = 3648.60; XP = 3658.02; RATE = 6.7083; FXP = 6.7060
CNY_ON = 6.7052; CNH = 6.7104
AU = 788.02; AUP = 792.82; TD = 788.18; TDP = 792.68
cny = lambda u, r=RATE: u * r / 31.1035
hero = cny(XAU); heroP = cny(XP, FXP)
print('hero', round(hero, 3), round(heroP, 3), 'chg', round((hero / heroP - 1) * 100, 3))
print('xau chg', round((XAU / XP - 1) * 100, 3), 'diff', round(XAU - XP, 2))
print('au chg', round((AU / AUP - 1) * 100, 3), 'diff', round(AU - AUP, 2))
print('td chg', round((TD / TDP - 1) * 100, 3))
print('fx chg', round((RATE / FXP - 1) * 100, 3), 'bp', round((RATE - FXP) * 10000))
print('amp', round((3689.74 - 3644.81) / XP * 100, 2))
print('hi pct', round((3689.74 / XP - 1) * 100, 2), 'open gap', round(3660.19 - XP, 2))
print('on', round(cny(XAU, CNY_ON), 2), 'cnh', round(cny(XAU, CNH), 2))
print('hero-on', round(hero - cny(XAU, CNY_ON), 2), 'cnh-hero', round(cny(XAU, CNH) - hero, 2))
print('au-hero', round(AU - hero, 2), 'au implied', round(AU * 31.1035 / RATE, 2), 'vs xau', round(AU * 31.1035 / RATE - XAU, 2))
for u in [3613, 3628, 3570, 3585, 3680, 3690, 3710, 3720, 3595, 3600, 3700, 3747, 3453, 3550, 3576]:
    print(u, round(cny(u), 2), int(round(cny(u))))
adv = ("周一亚市冲高 3689 后倒跌回 3648（-0.26%）。买："
       "3613-3628 美元（约 779-782 元/克） 试仓、3570-3585 美元（约 770-773 元/克） 加仓；"
       "卖：3680-3690 美元（约 794-796 元/克） 减仓、3710-3720 美元（约 800-802 元/克） 止盈，"
       "跌破 3595-3600 美元（约 775-776 元/克） 止损。仅供参考。")
print('adv len', len(adv))
