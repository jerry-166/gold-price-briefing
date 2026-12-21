# -*- coding: utf-8 -*-
import re, json, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q = open(os.path.join(BASE, '.workbuddy', 'tmp', 'q_20261221.txt'), encoding='utf-8').read()
def p(n):
    return re.search(r'var hq_str_%s="([^"]*)"' % n, q).group(1).split(',')
x = p('hf_XAU'); a = p('gds_AU9999'); t = p('gds_AUTD'); u = p('USDCNY'); c = p('fx_susdcnh'); di = p('DINIW')
XAU = float(x[0]); XP = float(x[7]); RATE = 6.7083; FXP = 6.7060
print('XAU', XAU, 'prev', XP, 'high', x[4], 'low', x[5], 'time', x[6], 'open', x[8], 'date', x[12])
print('XAU chg', round((XAU / XP - 1) * 100, 3))
print('AU', a[0], 'prev', a[7], 'high', a[4], 'low', a[5], 'time', a[6], 'open', a[8], 'date', a[12], 'chg', round((float(a[0]) / float(a[7]) - 1) * 100, 3))
print('TD', t[0], 'prev', t[7], 'high', t[4], 'low', t[5], 'time', t[6], 'open', t[8], 'chg', round((float(t[0]) / float(t[7]) - 1) * 100, 3))
print('USDCNY', u[:10])
print('CNH', c[:10])
print('DXY', di[:10])
hero = XAU * RATE / 31.1035; heroP = XP * FXP / 31.1035
print('hero', round(hero, 2), 'prev', round(heroP, 2), 'chg', round((hero / heroP - 1) * 100, 3))
print('fx chg', round((RATE / FXP - 1) * 100, 3))
print('amp', round((float(x[4]) - float(x[5])) / XP * 100, 2))
print('AU vs hero', round(float(a[0]) - hero, 1), 'implied USD', round(float(a[0]) * 31.1035 / RATE, 1))
print('CNH hero', round(XAU * 6.7098 / 31.1035, 1), 'ON', round(XAU * 6.7052 / 31.1035, 1))
k = open(os.path.join(BASE, '.workbuddy', 'tmp', 'k_xau_20261221.txt'), encoding='utf-8').read()
m = re.search(r'var _XAU=\(\[(.*)\]\);', k, re.S)
arr = json.loads('[' + m.group(1) + ']')
print(arr[-4:])
for usd in [3613, 3628, 3570, 3585, 3700, 3712, 3740, 3747, 3595, 3600, 3645, 3680, 3690, 3720, 3630, 3550]:
    print(usd, round(usd * RATE / 31.1035, 1), int(round(usd * RATE / 31.1035)))
