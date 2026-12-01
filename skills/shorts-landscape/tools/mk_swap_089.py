import json, os
B = 'F:\\숏츠 편집\\베지에 곡선 소스\\'
S = {
 '불운을 관리하는 게임의 확률 조작': ('089 불운을 관리하는 게임의 확률 조작', ['probability.mp4', 'DotaPRDShort.mp4']),
 '게이머를 속이는 게임의 3D 연출법': ('090 게이머를 속이는 게임의 3D 연출법', ['billboarding.mp4', 'billboarding-top-down.mp4']),
 '게이머에게 관대한 게임의 피격 판정': ('091 게이머에게 관대한 게임의 피격 판정', ['hitboxes.mp4']),
 '플레이어에 접대하는 게임의 난이도 조절': ('097 플레이어에 접대하는 게임의 난이도 조절', ['rubber-banding.mp4']),
 '랜덤 생성 던전을 게임이 만드는 방법': ('098 랜덤 생성 던전을 게임이 만드는 방법', ['isaac-gen.mp4', 'spelunky-gen.mp4', 'spelunky-gen - 복사본.mp4']),
}
out = {}
for title, (folder, files) in S.items():
    m = {}
    for f in files:
        new = B + folder + '\\' + os.path.splitext(f)[0] + ' 가로.mp4'
        assert os.path.exists(new), new
        m[f] = new
    out[title] = m
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'swap_089.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
