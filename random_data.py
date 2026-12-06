import random
from datetime import datetime, timedelta

import bd

bd.create()
bd.clear()

t = datetime.now() - timedelta(days=1)
temp = 22.0
hum = 55
bad = 0
bad_id = None
reason = ""
cool = False

for i in range(288):
    t += timedelta(minutes=5)
    time = t.strftime("%d.%m.%Y %H:%M")

    if cool:
        temp -= random.uniform(0.2, 0.8)
    else:
        temp += random.uniform(-0.4, 0.6)
    hum = max(35, min(80, hum + random.randint(-3, 3)))

    rid = bd.add_reading(round(temp, 1), hum, time)

    if temp > 25 and not cool:
        cool = True
        bd.add_cooling("вкл", "авто", time)
    elif temp < 23 and cool:
        cool = False
        bd.add_cooling("выкл", "авто", time)
    if temp > 25 or hum > 60:
        if bad == 0:
            bad_id = rid
            reason = "температура" if temp > 25 else "влажность"
        bad += 300
    elif bad > 0:
        bd.add_violation(bad_id, reason, bad, time)
        bad = 0

print("Показаний:", 288)
print("Нарушений:", bd.count_violations())
print("Общее время нарушений:", bd.violations_time() // 60, "мин")
for row in bd.last_violations()[:5]:
    print(row)
