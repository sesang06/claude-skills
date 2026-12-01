import json, os
B = 'F:\\숏츠 편집\\베지에 곡선 소스\\'
d = {
 '게임 카메라에 숨겨진 수학 기법': {'CameraDampingGraphShort.mp4': B + '080 게임 카메라에 숨겨진 수학 기법\\CameraDampingGraphShort 가로.mp4'},
 '게임 애니메이션을 만드는 수학': {'DampingShort (2).mp4': B + '082 게임 애니메이션을 만드는 수학\\DampingShort (2) 가로.mp4'},
}
for t, m in d.items():
    for k, v in m.items(): assert os.path.exists(v), v
json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'swap_M.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')
