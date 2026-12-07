# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except FileNotFoundError:
        print("파일을 찾을 수 없습니다: %s" % 경로)
        exit(1)
    return 행들



def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "음수": 0, "최댓값 초과": 0}


    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0:
            버림["음수"] += 1
            continue

        if 값 > 설정["최댓값"]:
            버림["최댓값 초과"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """(날짜, 분류, 수치) 목록을 분류별 수치 목록으로 묶는다."""
    묶음 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 묶음:
            묶음[분류] = []
        묶음[분류].append(값)
    return 묶음


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]

    묶음 = 묶기(남김)
    합계 = {분류: sum(값들) for 분류, 값들 in 묶음.items()}
    건수 = {분류: len(값들) for 분류, 값들 in 묶음.items()}
    최대 = {분류: max(값들) for 분류, 값들 in 묶음.items()}

    print()
    print("[분류별 합계]")
    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        print("  %-12s %10s %s" % (분류, format(합계[분류], ","), 단위))

    print()
    print("[분류별 건수]")
    for 분류 in sorted(건수, key=lambda k: -건수[k]):
        print("  %-12s %10s 건" % (분류, format(건수[분류], ",")))

    print()
    print("[분류별 최댓값]")
    for 분류 in sorted(최대, key=lambda k: -최대[k]):
        print("  %-12s %10s %s" % (분류, format(최대[분류], ","), 단위))

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 찾기(묶음, 찾을_분류):
    """분류 이름으로 찾아 그 분류의 합계 · 건수 · 최댓값 · 평균을 돌려준다.
    없는 분류면 None 을 돌려준다."""
    값들 = 묶음.get(찾을_분류.strip())
    if not 값들:
        return None
    return {"합계": sum(값들), "건수": len(값들),
            "최댓값": max(값들), "평균": sum(값들) / len(값들)}


def 찾기_화면(남김, 설정):
    """분류 이름을 입력받아 그 분류만 요약해 찍는다. 그냥 엔터면 끝낸다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)
    print()
    print("[분류 찾기] 분류: %s" % " · ".join(묶음))
    print("엔터 : 종료")
    while True:
        try:
            찾을_분류 = input("찾을 분류 : ")
        except EOFError:
            break
        if 찾을_분류.strip() == "":
            break
        결과 = 찾기(묶음, 찾을_분류)
        if 결과 is None:
            print("  '%s' 분류는 없습니다." % 찾을_분류.strip())
            continue
        print("  합계   %10s %s" % (format(결과["합계"], ","), 단위))
        print("  건수   %10s 건" % format(결과["건수"], ","))
        print("  최댓값 %10s %s" % (format(결과["최댓값"], ","), 단위))
        print("  평균   %10s %s" % (format(결과["평균"], ",.1f"), 단위))


def 내보내기(남김, 버림, 경로="결과.csv"):
    """분류별 합계 · 건수 · 최댓값과 버린 이유별 개수를 CSV 파일로 저장한다."""
    묶음 = 묶기(남김)
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰개 = csv.writer(f)
        쓰개.writerow(["분류", "합계", "건수", "최댓값"])
        for 분류 in sorted(묶음, key=lambda k: -sum(묶음[k])):
            값들 = 묶음[분류]
            쓰개.writerow([분류, sum(값들), len(값들), max(값들)])
        쓰개.writerow([])
        쓰개.writerow(["버린 이유", "개수"])
        for 이유, 개수 in 버림.items():
            쓰개.writerow([이유, 개수])
    return 경로


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    저장한_파일 = 내보내기(남김, 버림)
    print()
    print("결과를 %s 에 저장했습니다." % 저장한_파일)
    찾기_화면(남김, 설정)


if __name__ == "__main__":
    main()