# 📏 측정 창: 방 코드를 따로 저장한 적 없는 PC(기본 방 songpa-baro-care)도 "케어 노트 승인이 없어요"로 막히지 않고 서버 칸·측정자 목록으로 보내는지.
# vhsserver_t.py 를 그대로 쓰되 저장된 방 코드를 없애고 기본 방으로 확인해요 (8123 서버 필요)
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vhsserver_t.py'),encoding='utf-8').read()
a="localStorage.setItem('roomCode','ROOM1')"
assert a in src
exec(compile(src.replace(a,"localStorage.removeItem('roomCode')").replace('ROOM1','songpa-baro-care'),'vhsroomdef','exec'))
