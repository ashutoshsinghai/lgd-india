# Find a place by name

Don't know the LGD code? Search by name. The dataset covers 633,167 villages, 266K gram panchayats, 7K blocks, 826 districts — most real places are in there.

## Name → full hierarchy

Get `state › district › sub-district › village` with LGD codes, from a name search:

```sql
SELECT v.state_slug,
       d.district_name_en,
       s.subdistrict_name_en,
       v.village_name_en,
       v.village_code
FROM villages v
JOIN subdistricts s ON v.subdistrict_code = s.subdistrict_code
JOIN districts    d ON v.district_code    = d.district_code
WHERE v.village_name_en LIKE 'Adagal%';
```
```
state_slug  district_name_en  subdistrict_name_en  village_name_en  village_code
----------  ----------------  -------------------  ---------------  ------------
karnataka   Bagalkote         Badami               Adagal           598748
karnataka   Shivamogga        Hosanagara           Adagalale        938589
karnataka   Shivamogga        Sagar                Adagalale        607359
odisha      Rayagada          Muniguda             Adagalu          424538
```

## Fuzzy search across all of India

```sql
-- Find every place whose name contains "Srinivas"
SELECT state_slug, district_name_en, village_name_en, village_code
FROM villages
WHERE village_name_en LIKE '%Srinivas%'
LIMIT 10;
```
```
state_slug      district_name_en  village_name_en         village_code
--------------  ----------------  ----------------------  ------------
andhra-pradesh  Chittoor          Srinivasapuram          596397
andhra-pradesh  Srikakulam        Srinivasacharyulu Peta  581398
andhra-pradesh  Tirupati          Srinivasapuram          593721
andhra-pradesh  Tirupati          Srinivasapuram          595999
andhra-pradesh  Tirupati          Srinivasaudasipuram     595746
...
```

## Python helper — one function, any place type

```python
import sqlite3

# Map each table to the column you want to search by name
NAME_COL = {
    "states":                   "state_name",
    "districts":                "district_name_en",
    "subdistricts":             "subdistrict_name_en",
    "villages":                 "village_name_en",
    "blocks":                   "block_name_en",
    "pri_local_bodies":         "local_body_name_en",
    "urban_local_bodies":       "local_body_name_en",
    "traditional_local_bodies": "local_body_name_en",
}

def find_place(con, name, table="villages"):
    """Case-insensitive partial match. Returns list of rows with LGD codes."""
    sql = f"SELECT * FROM {table} WHERE {NAME_COL[table]} LIKE ? LIMIT 20"
    return con.execute(sql, (f"%{name}%",)).fetchall()

con = sqlite3.connect("lgd.sqlite")
con.row_factory = sqlite3.Row

for row in find_place(con, "Bagalkote", table="districts"):
    print(row["state_slug"], row["district_name_en"], row["district_code"])
# → karnataka Bagalkote 524
```

## Gotchas

- **Spelling variants** — names are stored exactly as LGD publishes them. `Bagalkot` and `Bagalkote` both appear across years. Always use `LIKE '%...%'` for forgiving matches.
- **Case** — use `COLLATE NOCASE` for case-insensitive exact matches: `WHERE village_name_en = 'bagalkote' COLLATE NOCASE`.
- **Duplicates** — thousands of villages share names across states (think "Rampur"). Always carry `state_slug` or `state_code` in your filter when it matters.
- **True fuzzy search** — for edit distance or phonetic matching (Soundex, Metaphone), load the relevant table into SQLite's FTS5 virtual table or an external search index.

## See also

- [USAGE.md](USAGE.md) — full schema + joins
- [QUICKSTART.md](QUICKSTART.md) — language-specific snippets
