#!/usr/bin/env python3
"""Convert string-format records 435-450 to the canonical object schema (PR spec).
Data is faithful to the actual string content in data/coaches.json (read 2026-12-01).
WinPct is computed from each 'W-L' Record string (rounded to 4 dp)."""
import json, subprocess, os

REPO = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(REPO, "data", "coaches.json")

def wpct(rec):
    if not rec: return None
    w, l = rec.split("-"); w, l = int(w), int(l)
    return round(w / (w + l), 4) if (w + l) else None

O = lambda org, role, s, e: {"Organization": org, "Role": role, "Start": s, "End": e}
def H(org, s, e, rec=None):
    d = {"Organization": org, "Role": "Head Coach", "Start": s, "End": e}
    if rec: d["Record"] = rec
    return d
def P(season, tour, res, school):
    return {"Season": season, "Tournament": tour, "Result": res, "School": school}

CONV = [
# 435 Amir Abdur-Rahim (South Florida, 2023) — died 2024-10-24
(435, {
 "Background": [
   O("Murray State","Graduate Assistant","2006","2007"),
   O("Georgia Tech","Director of Player Development","2007","2008"),
   O("Murray State","Assistant Coach","2008","2011"),
   O("College of Charleston","Assistant Coach","2012","2014"),
   O("Texas A&M","Assistant Coach","2014","2018"),
   O("Georgia","Assistant Coach","2018","2019"),
   H("Kennesaw State","2019","2023"),
   H("South Florida","2023","2024"),
 ],
 "Education": [
   {"Undergraduate College":"Southeastern Louisiana","Undergraduate Year":2004,"Undergraduate Degree":"B.S."},
   {"Graduate College":"Murray State","Graduate Year":None,"Graduate Degree":"M.S. (Organizational Communication)"},
 ],
 "HeadCoachingRecords": [
   H("Kennesaw State","2019","2023","45-74"),
   H("South Florida","2023","2024","25-8"),
 ],
 "PostseasonExperience": [
   P("2022-23","ASUN","Regular-Season + Tournament Champion","Kennesaw State"),
   P("2022-23","NCAA","First Round (to No. 3 Xavier)","Kennesaw State"),
   P("2023-24","AAC","Regular-Season Champion","South Florida"),
   P("2023-24","NIT","Second Round","South Florida"),
 ],
}),
# 436 Kevin Johnson (Southern, 2023)
(436, {
 "Background": [
   O("Northwestern State","Assistant Coach","1989","1990"),
   O("Oldham Celtics (Ireland)","Coach","1990","1992"),
   O("Bryan HS (Tex.)","Assistant Coach","1992","1996"),
   O("Texas-Pan American","Assistant Coach","1996","1997"),
   O("Centenary","Assistant Coach","1997","1999"),
   H("Centenary","1999","2005"),
   O("Louisiana Tech","Assistant Coach","2005","2007"),
   O("Nicholls","Assistant Coach","2007","2010"),
   O("Louisiana-Lafayette","Assistant Coach","2010","2019"),
   O("Tulane","Assistant Coach","2019","2023"),
   H("Southern","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Texas-Pan American (UT Rio Grande Valley)","Undergraduate Year":1988,"Undergraduate Degree":"B.S."},
 ],
 "HeadCoachingRecords": [
   H("Centenary","1999","2005","65-100"),
   H("Southern","2023",None,"55-43"),
 ],
 "PostseasonExperience": [
   P("2024-25","SWAC","Regular-Season Champion + COY","Southern"),
   P("2017-18","Sun Belt","Regular-Season Champion (on staff)","Louisiana-Lafayette"),
   P("2013-14","NCAA","Tournament (on staff)","Louisiana-Lafayette"),
 ],
}),
# 437 Rob Jeter (Southern Utah, 2023)
(437, {
 "Background": [
   O("UW-Platteville","Assistant Coach","1994","1998"),
   O("Marquette","Assistant Coach","1998","1999"),
   O("Milwaukee","Assistant Coach","1999","2001"),
   O("Wisconsin","Assistant Coach","2001","2005"),
   H("Milwaukee","2005","2016"),
   O("UNLV","Assistant Coach","2016","2018"),
   O("Minnesota","Assistant Coach","2018","2020"),
   H("Western Illinois","2020","2023"),
   H("Southern Utah","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Wisconsin-Platteville","Undergraduate Year":1991,"Undergraduate Degree":"B.S. (Business Administration)"},
   {"Graduate College":"Wisconsin-Platteville","Graduate Year":2001,"Graduate Degree":"M.S."},
 ],
 "HeadCoachingRecords": [
   H("Milwaukee","2005","2016","184-170"),
   H("Western Illinois","2020","2023","39-45"),
   H("Southern Utah","2023",None,"32-62"),
 ],
 "PostseasonExperience": [
   P("2005-06","Horizon League","Tournament + Regular-Season Champion","Milwaukee"),
   P("2005-06","NCAA","First Round (beat No. 6 Oklahoma)","Milwaukee"),
   P("2010-11","Horizon League","Regular-Season Champion","Milwaukee"),
   P("2013-14","Horizon League","Tournament Champion","Milwaukee"),
   P("2021-22","TBC","First Round","Western Illinois"),
 ],
}),
# 438 Rick Pitino (St. John's, 2023)
(438, {
 "Background": [
   O("Hawaii","Graduate Assistant","1974","1975"),
   O("Hawaii","Assistant Coach","1975","1976"),
   O("Hawaii","Interim Head Coach","1975","1976"),
   O("Syracuse","Assistant Coach","1976","1978"),
   H("Boston University","1978","1983"),
   O("New York Knicks","Assistant Coach","1983","1985"),
   H("Providence","1985","1987"),
   O("New York Knicks","Head Coach","1987","1989"),
   H("Kentucky","1989","1997"),
   O("Boston Celtics","President / Head Coach","1997","2001"),
   H("Louisville","2001","2017"),
   H("Panathinaikos","2018","2020"),
   H("Iona","2020","2023"),
   H("St. John's","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Massachusetts","Undergraduate Year":1974,"Undergraduate Degree":"B.A."},
 ],
 "HeadCoachingRecords": [
   H("Hawaii","1975","1976","2-4"),
   H("Boston University","1978","1983","91-51"),
   H("Providence","1985","1987","42-23"),
   H("New York Knicks","1987","1989"),
   H("Kentucky","1989","1997","219-50"),
   H("Boston Celtics","1997","2001"),
   H("Louisville","2001","2017","416-143"),
   H("Panathinaikos","2018","2020"),
   H("Iona","2020","2023","64-22"),
   H("St. John's","2023",None,"81-25"),
 ],
 "PostseasonExperience": [
   P("1986-87","NCAA","Final Four","Providence"),
   P("1992-93","NCAA","Final Four","Kentucky"),
   P("1995-96","NCAA","Champion","Kentucky"),
   P("1996-97","NCAA","Runner-Up (National Title Game)","Kentucky"),
   P("2012-13","NCAA","Champion","Louisville"),
   P("2020-21","NCAA","First Round","Iona"),
   P("2022-23","NCAA","First Round","Iona"),
   P("2024-25","Big East","Regular-Season + Tournament Champion","St. John's"),
   P("2024-25","NCAA","Second Round","St. John's"),
   P("2025-26","Big East","Regular-Season + Tournament Champion","St. John's"),
   P("2025-26","NCAA","Sweet 16","St. John's"),
 ],
}),
# 439 Adrian Autry (Syracuse, 2023) — moved to Virginia 2026
(439, {
 "Background": [
   O("Bishop Ireton HS","Associate Head Coach","2006","2007"),
   O("Paul VI HS","Assistant Coach","2007","2008"),
   O("Virginia Tech","Director of Basketball Operations","2008","2010"),
   O("Virginia Tech","Assistant Coach","2010","2011"),
   O("Syracuse","Assistant Coach","2011","2016"),
   O("Syracuse","Associate Head Coach","2016","2023"),
   H("Syracuse","2023","2026"),
   O("Virginia","Assistant Coach","2026",None),
 ],
 "Education": [
   {"Undergraduate College":"Syracuse","Undergraduate Year":1994,"Undergraduate Degree":"B.A. (Speech Communication)"},
 ],
 "HeadCoachingRecords": [
   H("Syracuse","2023","2026","49-48"),
 ],
 "PostseasonExperience": [
   P("2013-14","NCAA","Final Four (on staff)","Syracuse"),
   P("2016-17","NCAA","Final Four (on staff)","Syracuse"),
 ],
}),
# 440 Adam Fisher (Temple, 2023)
(440, {
 "Background": [
   O("Villanova","Graduate Manager","2007","2009"),
   O("Boston University","Director of Basketball Operations","2009","2011"),
   O("Penn State","Video Coordinator","2011","2012"),
   O("Penn State","Director of Player Development","2012","2015"),
   O("Miami","Assistant Coach","2015","2021"),
   O("Penn State","Associate Head Coach","2021","2023"),
   H("Temple","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Penn State","Undergraduate Year":2006,"Undergraduate Degree":"B.S. (Kinesiology)"},
   {"Graduate College":"Villanova","Graduate Year":2009,"Graduate Degree":"M.S. (Education Leadership)"},
 ],
 "HeadCoachingRecords": [
   H("Temple","2023",None,"49-51"),
 ],
 "PostseasonExperience": [
   P("2008-09","NCAA","Final Four (on staff)","Villanova"),
   P("2024-25","AAC","Final","Temple"),
   P("2025-26","AAC","Second Round","Temple"),
   P("2026-27","AAC","First Round","Temple"),
 ],
}),
# 441 Jim Shaw (Texas A&M-Corpus Christi, 2023)
(441, {
 "Background": [
   O("UTEP","Graduate Assistant","2003","2005"),
   O("Nebraska","Video Coordinator","2006","2012"),
   O("Texas Tech","Director of Basketball Operations","2012","2013"),
   O("Texas State","Director of Basketball Operations","2013","2014"),
   O("Texas State","Assistant Coach","2014","2020"),
   O("Tarleton State","Assistant Coach","2020","2021"),
   O("Texas A&M-Corpus Christi","Assistant Coach","2021","2023"),
   O("Texas A&M-Corpus Christi","Associate Head Coach","2023","2023"),
   H("Texas A&M-Corpus Christi","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Grinnell","Undergraduate Year":2003,"Undergraduate Degree":"B.S."},
   {"Graduate College":"UTEP","Graduate Year":2005,"Graduate Degree":"M.S."},
 ],
 "HeadCoachingRecords": [
   H("Texas A&M-Corpus Christi","2023",None,"59-41"),
 ],
 "PostseasonExperience": [
   P("2023-24","NCAA","First Four (on staff / first as HC context)","Texas A&M-Corpus Christi"),
   P("2023-24","Southland","Semifinal","Texas A&M-Corpus Christi"),
   P("2023-24","CIT","First Round","Texas A&M-Corpus Christi"),
   P("2022-23","Southland","Regular-Season + Tournament Champion (on staff)","Texas A&M-Corpus Christi"),
 ],
}),
# 442 Grant McCasland (Texas Tech, 2023)
(442, {
 "Background": [
   O("Texas Tech","Director of Operations","1999","2001"),
   O("Northeastern JC","Assistant Coach","2001","2003"),
   H("Midland College","2004","2009"),
   H("Midwestern State","2009","2011"),
   O("Baylor","Assistant Coach","2011","2016"),
   H("Arkansas State","2016","2017"),
   H("North Texas","2017","2023"),
   H("Texas Tech","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Baylor","Undergraduate Year":1999,"Undergraduate Degree":"B.S."},
   {"Graduate College":"Texas Tech","Graduate Year":2001,"Graduate Degree":"M.S."},
 ],
 "HeadCoachingRecords": [
   H("Midland College","2004","2009"),
   H("Midwestern State","2009","2011","56-12"),
   H("Arkansas State","2016","2017","20-12"),
   H("North Texas","2017","2023","135-65"),
   H("Texas Tech","2023",None,"74-31"),
 ],
 "PostseasonExperience": [
   P("2005-06","NJCAA","Elite Eight","Midland College"),
   P("2007-08","NJCAA","Champion","Midland College"),
   P("2009-10","NCAA D-II","Elite Eight","Midwestern State"),
   P("2010-11","NCAA D-II","Elite Eight","Midwestern State"),
   P("2013-14","NIT","Champion (on staff)","Baylor"),
   P("2020-21","C-USA","Tournament Champion","North Texas"),
   P("2022-23","NIT","Champion","North Texas"),
   P("2024-25","NCAA","Elite Eight","Texas Tech"),
   P("2025-26","NCAA","Second Round","Texas Tech"),
 ],
}),
# 443 KT Turner (UT Arlington, 2023)
(443, {
 "Background": [
   O("Panola","Assistant Coach","2005","2006"),
   O("Redlands CC","Assistant Coach","2006","2007"),
   O("Northern Arizona","Assistant Coach","2007","2008"),
   O("Cowley","Assistant Coach","2008","2009"),
   O("Hutchinson CC","Assistant Coach","2009","2011"),
   O("Texas A&M-Corpus Christi","Assistant Coach","2011","2012"),
   O("Wichita State","Assistant Coach","2012","2013"),
   O("SMU","Assistant Coach","2013","2016"),
   O("SMU","Associate Head Coach","2016","2020"),
   O("Texas","Associate Head Coach","2020","2021"),
   O("Oklahoma","Associate Head Coach","2021","2022"),
   O("Kentucky","Assistant Coach","2022","2023"),
   H("UT Arlington","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Oklahoma City University","Undergraduate Year":2003,"Undergraduate Degree":"B.S. (Criminal Justice)"},
 ],
 "HeadCoachingRecords": [
   H("UT Arlington","2023",None,"51-46"),
 ],
 "PostseasonExperience": [
   P("2012-13","NCAA","Final Four (on staff)","Wichita State"),
   P("2023-24","WAC","Championship Game","UT Arlington"),
   P("2025-26","WAC","Semifinal","UT Arlington"),
 ],
}),
# 444 Danny Sprinkle (Utah State, 2023) — left for Washington 2024
(444, {
 "Background": [
   O("Cal State Northridge","Graduate Assistant","2000","2001"),
   O("Cal State Northridge","Assistant Coach","2001","2006"),
   O("Montana State","Assistant Coach","2006","2008"),
   O("Cal State Northridge","Assistant Coach","2008","2013"),
   O("Cal State Fullerton","Assistant Coach","2013","2019"),
   H("Montana State","2019","2023"),
   H("Utah State","2023","2024"),
   O("Washington","Head Coach","2024",None),
 ],
 "Education": [
   {"Undergraduate College":"Montana State","Undergraduate Year":2000,"Undergraduate Degree":"B.S. (Health and Human Development)"},
 ],
 "HeadCoachingRecords": [
   H("Montana State","2019","2023","81-43"),
   H("Utah State","2023","2024","28-7"),
 ],
 "PostseasonExperience": [
   P("2021-22","Big Sky","Regular-Season + Tournament Champion","Montana State"),
   P("2021-22","NCAA","Tournament (first in 26 years)","Montana State"),
   P("2022-23","Big Sky","Tournament Champion","Montana State"),
   P("2022-23","NCAA","Tournament (second-straight)","Montana State"),
   P("2023-24","Mountain West","Regular-Season Champion + COY","Utah State"),
   P("2023-24","NCAA","Round of 32","Utah State"),
 ],
}),
# 445 Todd Phillips (Utah Valley, 2023)
(445, {
 "Background": [
   O("Westminster College (Utah)","Assistant Coach","2000","2008"),
   O("Salt Lake Community College","Assistant Coach","2008","2011"),
   H("Salt Lake Community College","2011","2019"),
   O("Utah Valley","Assistant Coach","2019","2021"),
   O("Utah Valley","Associate Head Coach","2021","2023"),
   H("Utah Valley","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Lewis-Clark State","Undergraduate Year":1999,"Undergraduate Degree":"B.S. (Education / Kinesiology)"},
   {"Graduate College":"University of Utah","Graduate Year":2003,"Graduate Degree":"M.S. (Education Administration)"},
 ],
 "HeadCoachingRecords": [
   H("Salt Lake Community College","2011","2019","205-58"),
   H("Utah Valley","2023",None,"66-34"),
 ],
 "PostseasonExperience": [
   P("2015-16","NJCAA","Champion + COY","Salt Lake Community College"),
   P("2020-21","WAC","Regular-Season Champion (on staff)","Utah Valley"),
   P("2022-23","WAC","Regular-Season Champion (on staff)","Utah Valley"),
   P("2022-23","NIT","Semifinal (on staff)","Utah Valley"),
   P("2024-25","WAC","Regular-Season Champion + COY","Utah Valley"),
   P("2025-26","WAC","Regular-Season + Tournament Champion","Utah Valley"),
   P("2024-25","NIT","First Round","Utah Valley"),
   P("2025-26","NIT","First Round","Utah Valley"),
 ],
}),
# 446 Ryan Odom (VCU, 2023) — moved to Virginia 2025
(446, {
 "Background": [
   O("South Florida","Graduate Assistant","1996","1997"),
   O("Furman","Assistant Coach","1997","1999"),
   O("UNC Asheville","Assistant Coach","1999","2000"),
   O("American","Assistant Coach","2000","2003"),
   O("Virginia Tech","Assistant Coach","2003","2010"),
   O("Charlotte","Assistant Coach","2010","2015"),
   O("Charlotte","Interim Head Coach","2015","2015"),
   H("Lenoir-Rhyne","2015","2016"),
   H("UMBC","2016","2021"),
   H("Utah State","2021","2023"),
   H("VCU","2023","2025"),
   H("Virginia","2025",None),
 ],
 "Education": [
   {"Undergraduate College":"Hampden-Sydney","Undergraduate Year":1996,"Undergraduate Degree":"B.A. (Economics)"},
 ],
 "HeadCoachingRecords": [
   H("Lenoir-Rhyne","2015","2016","21-10"),
   H("UMBC","2016","2021","97-60"),
   H("Utah State","2021","2023","44-25"),
   H("VCU","2023","2025","52-21"),
   H("Virginia","2025",None,"30-6"),
 ],
 "PostseasonExperience": [
   P("2015-16","NCAA D-II","Sweet 16","Lenoir-Rhyne"),
   P("2016-17","CIT","Semifinal","UMBC"),
   P("2017-18","America East","Tournament Champion + COY","UMBC"),
   P("2017-18","NCAA","Round of 64 (No. 16 seed beat No. 1 Virginia)","UMBC"),
   P("2020-21","America East","Regular-Season Champion + COY","UMBC"),
   P("2022-23","NCAA","Round of 64","Utah State"),
   P("2023-24","NIT","Quarterfinal","VCU"),
   P("2024-25","Atlantic 10","Regular-Season + Tournament Champion","VCU"),
   P("2024-25","NCAA","Round of 64","VCU"),
 ],
}),
# 447 Roger Powell Jr. (Valparaiso, 2023)
(447, {
 "Background": [
   O("Valparaiso","Assistant Coach","2011","2016"),
   O("Vanderbilt","Associate Head Coach","2016","2019"),
   O("Gonzaga","Assistant Coach","2019","2023"),
   H("Valparaiso","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Illinois","Undergraduate Year":2005,"Undergraduate Degree":"B.S."},
 ],
 "HeadCoachingRecords": [
   H("Valparaiso","2023",None,"42-59"),
 ],
 "PostseasonExperience": [
   P("2015-16","Horizon League","Regular-Season Champion (on staff)","Valparaiso"),
   P("2020-21","NCAA","National Runner-Up (on staff)","Gonzaga"),
 ],
}),
# 448 Josh Eilert (West Virginia, 2023) — interim; later Utah/Wichita St
(448, {
 "Background": [
   O("Kansas State","Graduate Assistant","2005","2007"),
   O("West Virginia","Video Coordinator","2007","2013"),
   O("West Virginia","Coordinator / Director of Basketball Operations","2013","2022"),
   O("West Virginia","Assistant Coach","2022","2023"),
   O("West Virginia","Interim Head Coach","2023","2024"),
   O("Utah","Assistant Coach","2024","2025"),
   O("Utah","Interim Head Coach","2025","2025"),
   O("Wichita State","Assistant Coach","2025",None),
 ],
 "Education": [
   {"Undergraduate College":"Kansas State","Undergraduate Year":2004,"Undergraduate Degree":"B.S. (Marketing)"},
   {"Graduate College":"Kansas State","Graduate Year":2007,"Graduate Degree":"M.S. (College Student Personnel / Intercollegiate Athletics)"},
 ],
 "HeadCoachingRecords": [
   H("West Virginia","2023","2024","9-23"),
   H("Utah","2025","2025","1-5"),
 ],
 "PostseasonExperience": [
   P("2010-11","NCAA","Final Four (on staff)","West Virginia"),
   P("2024-25","CBC","First Round (as interim HC)","Utah"),
 ],
}),
# 449 Chad Boudreau (Western Illinois, 2023)
(449, {
 "Background": [
   O("Hannibal-LaGrange","Graduate Assistant (Women's)","1995","1995"),
   O("Indian Hills","Lead Assistant","1999","2005"),
   O("Milwaukee","Assistant Coach","2005","2016"),
   O("Wisconsin-Whitewater","Assistant Coach","2016","2017"),
   H("Highland Community College","2017","2020"),
   O("Western Illinois","Associate Head Coach","2020","2023"),
   O("Western Illinois","Interim Head Coach","2023","2023"),
   H("Western Illinois","2023",None),
 ],
 "Education": [
   {"Undergraduate College":"Hannibal-LaGrange","Undergraduate Year":1995,"Undergraduate Degree":"B.A. (Education)"},
   {"Graduate College":"Southwest Baptist","Graduate Year":1999,"Graduate Degree":"M.Ed."},
 ],
 "HeadCoachingRecords": [
   H("Highland Community College","2017","2020","76-21"),
   H("Western Illinois","2023",None,"38-57"),
 ],
 "PostseasonExperience": [
   P("2005-06","NCAA","Tournament (on staff, upset over Oklahoma)","Milwaukee"),
   P("2017-18","Arrowhead","Regular-Season Champion + COY","Highland Community College"),
   P("2019-20","Arrowhead","Regular-Season Champion + COY","Highland Community College"),
   P("2018-19","NJCAA Region IV","COY","Highland Community College"),
   P("2019-20","NJCAA Region IV","COY","Highland Community College"),
 ],
}),
# 450 Steve Lutz (Western Kentucky, 2023) — moved to Oklahoma State 2024
(450, {
 "Background": [
   O("Incarnate Word","Assistant Coach","1995","1999"),
   O("Garden City CC","Assistant Coach","1999","2000"),
   O("Stephen F. Austin","Recruiting Coordinator","2000","2006"),
   O("SMU","Recruiting Coordinator","2006","2010"),
   O("Creighton","Assistant Coach","2010","2017"),
   O("Purdue","Assistant Coach","2017","2021"),
   H("Texas A&M-Corpus Christi","2021","2023"),
   H("Western Kentucky","2023","2024"),
   H("Oklahoma State","2024",None),
 ],
 "Education": [
   {"Undergraduate College":"Texas Lutheran","Undergraduate Year":1995,"Undergraduate Degree":"B.S."},
   {"Graduate College":"Incarnate Word","Graduate Year":1997,"Graduate Degree":"B.S."},
 ],
 "HeadCoachingRecords": [
   H("Texas A&M-Corpus Christi","2021","2023","47-23"),
   H("Western Kentucky","2023","2024","22-12"),
 ],
 "PostseasonExperience": [
   P("2021-22","NCAA","First Four","Texas A&M-Corpus Christi"),
   P("2022-23","Southland","Regular-Season + Tournament Champion","Texas A&M-Corpus Christi"),
   P("2022-23","NCAA","Round of 64 (first-ever program NCAA win)","Texas A&M-Corpus Christi"),
   P("2023-24","Conference USA","Tournament Champion","Western Kentucky"),
   P("2023-24","NCAA","Round of 64","Western Kentucky"),
   P("2017-18","NCAA","Sweet 16 (on staff)","Purdue"),
   P("2018-19","NCAA","Elite Eight (on staff)","Purdue"),
 ],
}),
]

def commit(msg):
    subprocess.run(["git","add","data/coaches.json"], cwd=REPO, check=True)
    subprocess.run(["git","commit","-m",msg], cwd=REPO, check=True)
    p = subprocess.run(["git","push"], cwd=REPO, check=True, capture_output=True, text=True)
    lines = (p.stdout+p.stderr).strip().splitlines()
    return lines[-1] if lines else ""

def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    results = []
    for idx, nf in CONV:
        rec = data[idx]
        name, school, year = rec["Coach Name"], rec["School"], rec["Year"]
        hcr = []
        for h in nf["HeadCoachingRecords"]:
            h = dict(h)
            if h.get("Record"):
                h["WinPct"] = wpct(h["Record"])
            hcr.append(h)
        newrec = {
            "School": rec["School"], "Conference": rec["Conference"],
            "Coach Name": rec["Coach Name"], "Year": rec["Year"],
            "Background": nf["Background"], "Education": nf["Education"],
            "HeadCoachingRecords": hcr,
        }
        if nf.get("PostseasonExperience"):
            newrec["PostseasonExperience"] = nf["PostseasonExperience"]
        newrec["Sources"] = rec.get("Sources", [])
        newrec["ResearchDate"] = rec.get("ResearchDate", "2026-12-01")
        data[idx] = newrec
        s = json.dumps(data, indent=2, ensure_ascii=False); json.loads(s)
        with open(DATA, "w", encoding="utf-8") as f:
            f.write(s + "\n")
        msg = (f"{name} ({school}, {year}) — convert string fields to canonical "
               f"object schema (Background/Education/HeadCoachingRecords/"
               f"PostseasonExperience objects; WinPct computed from Record)")
        try:
            tail = commit(msg)
            results.append({"idx": idx, "name": name, "school": school, "status": "OK", "remote": tail})
        except subprocess.CalledProcessError as e:
            results.append({"idx": idx, "name": name, "school": school, "status": "COMMIT FAIL", "err": str(e)})
            break
    print(json.dumps(results, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
