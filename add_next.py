#!/usr/bin/env python3
"""Append the next 2 unprocessed CSV rows (2023 Bucknell / 2023 Wichita State)
as canonical object-schema records, committing each individually."""
import json, subprocess, os

REPO = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(REPO, "data", "coaches.json")

def wpct(rec):
    if not rec: return None
    w, l = rec.split("-"); w, l = int(w), int(l)
    return round(w / (w + l), 4) if (w + l) else None

RECORDS = [
{
 "School": "Bucknell", "Conference": "Pat", "Coach Name": "John Griffin", "Year": 2023,
 "Background": [
   {"Organization":"Indiana Pacers","Role":"Video Coordinator","Start":"2010","End":"2011"},
   {"Organization":"Rider","Role":"Director of Basketball Operations","Start":"2012","End":"2012"},
   {"Organization":"Rider","Role":"Assistant Coach","Start":"2013","End":"2015"},
   {"Organization":"Bucknell","Role":"Assistant Coach","Start":"2015","End":"2019"},
   {"Organization":"Saint Joseph's","Role":"Associate Head Coach","Start":"2019","End":"2023"},
   {"Organization":"Bucknell","Role":"Head Coach","Start":"2023","End":None},
 ],
 "Education": [
   {"Undergraduate College":"Bucknell","Undergraduate Year":2008,"Undergraduate Degree":None},
 ],
 "HeadCoachingRecords": [
   {"Organization":"Bucknell","Role":"Head Coach","Start":"2023","End":None},
 ],
 "PostseasonExperience": [
   {"Season":"2016-17","Tournament":"NCAA","Result":"Tournament (on staff)","School":"Bucknell"},
   {"Season":"2017-18","Tournament":"NCAA","Result":"Tournament (on staff)","School":"Bucknell"},
   {"Season":"2017-18","Tournament":"Patriot League","Result":"Regular-Season + Tournament Champion (on staff)","School":"Bucknell"},
   {"Season":"2024-25","Tournament":"Patriot League","Result":"Regular-Season Champion + COY","School":"Bucknell"},
 ],
 "Sources": [
   "https://en.wikipedia.org/wiki/John_Griffin_III",
   "https://bucknellbison.com/news/2023/3/21/mens-basketball-john-griffin-iii-08-named-mens-basketball-head-coach-at-bucknell",
   "https://bucknellbison.com/staff-directory/john-griffin-iii/401",
 ],
 "ResearchDate": "2026-12-01",
},
{
 "School": "Wichita State", "Conference": "Amer", "Coach Name": "Paul Mills", "Year": 2023,
 "Background": [
   {"Organization":"North Belt Christian Academy","Role":"Head Coach","Start":"1996","End":"1999"},
   {"Organization":"Fort Bend Baptist Academy","Role":"Head Coach","Start":"1999","End":"2002"},
   {"Organization":"Rice","Role":"Video Coordinator","Start":"2002","End":"2003"},
   {"Organization":"Baylor","Role":"Assistant Coach","Start":"2003","End":"2017"},
   {"Organization":"Oral Roberts","Role":"Head Coach","Start":"2017","End":"2023"},
   {"Organization":"Wichita State","Role":"Head Coach","Start":"2023","End":None},
 ],
 "Education": [
   {"Undergraduate College":"Texas A&M","Undergraduate Year":1996,"Undergraduate Degree":"B.S."},
 ],
 "HeadCoachingRecords": [
   {"Organization":"Oral Roberts","Role":"Head Coach","Start":"2017","End":"2023","Record":"106-84"},
   {"Organization":"Wichita State","Role":"Head Coach","Start":"2023","End":None,"Record":"65-47"},
 ],
 "PostseasonExperience": [
   {"Season":"2020-21","Tournament":"Summit League","Result":"Tournament Champion","School":"Oral Roberts"},
   {"Season":"2022-23","Tournament":"Summit League","Result":"Regular-Season + Tournament Champion + COY","School":"Oral Roberts"},
   {"Season":"2022-23","Tournament":"Summit League","Result":"30-5 season, swept Summit regular-season + tournament","School":"Oral Roberts"},
 ],
 "Sources": [
   "https://en.wikipedia.org/wiki/Paul_Mills",
   "https://www.sports-reference.com/cbb/coaches/paul-mills-1.html",
   "https://goshockers.com/sports/mens-basketball/roster/coaches/paul-mills/1372",
 ],
 "ResearchDate": "2026-12-01",
},
]

def commit(msg):
    subprocess.run(["git","add","data/coaches.json"], cwd=REPO, check=True)
    subprocess.run(["git","commit","-m",msg], cwd=REPO, check=True)
    p = subprocess.run(["git","push"], cwd=REPO, check=True, capture_output=True, text=True)
    lines=(p.stdout+p.stderr).strip().splitlines()
    return lines[-1] if lines else ""

def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    # guard against duplicates
    have = set((r["Year"], r["School"], r["Coach Name"]) for r in data)
    results=[]
    for rec in RECORDS:
        key=(rec["Year"],rec["School"],rec["Coach Name"])
        if key in have:
            results.append({"key":key,"status":"SKIP (already present)"}); continue
        for h in rec["HeadCoachingRecords"]:
            if h.get("Record"): h["WinPct"]=wpct(h["Record"])
        data.append(rec)
        have.add(key)
        s=json.dumps(data, indent=2, ensure_ascii=False); json.loads(s)
        with open(DATA,"w",encoding="utf-8") as f: f.write(s+"\n")
        msg=(f"Row {rec['Year']} {rec['School']} — {rec['Coach Name']} "
             f"(new object-schema record; Background/Education/HeadCoachingRecords/"
             f"PostseasonExperience objects; WinPct computed; sources cited)")
        try:
            tail=commit(msg); results.append({"key":key,"status":"OK","remote":tail,"total":len(data)})
        except subprocess.CalledProcessError as e:
            results.append({"key":key,"status":"COMMIT FAIL","err":str(e)}); break
    print(json.dumps(results, indent=1, ensure_ascii=False))

if __name__=="__main__":
    main()
