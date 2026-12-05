# MLPCiv leader personality migration

This branch splits MLPCiv's existing leader data into identity and AI behavior.
It does not tune the AI fields or introduce any alternate personalities.

- `CIV4LeaderHeadInfos.xml` keeps leader IDs, art, traits, favorites and music.
- `CIV4LeaderPersonalityInfos.xml` holds the AI fields under matching `LEADERPERSONALITY_` IDs.
- `CIV4CivilizationsSchema.xml` is the unchanged schema from the pinned AdvCiv feature. `CIV4CivilizationInfos.xml` is unchanged.

## Start drafting a variant

For example, add a record **after** `LEADERPERSONALITY_RUSA` in `CIV4LeaderPersonalityInfos.xml`. Give it a unique `Type`, set `ParentPersonality` to `LEADERPERSONALITY_RUSA`, and include only the AI fields it should override. For a keyed list such as `Flavors`, set an inherited entry to `0` to clear it.

Add a second `Personality` under `LEADER_RUSA`'s `Personalities` list in `CIV4LeaderHeadInfos.xml`. Set its `PersonalityType` to the new ID and give it a positive `iWeight`. Keep the original entry first if it should remain the fallback for saves made with the pre-feature DLL. Two entries at weight `1` have equal chances in the normal selection pool.

## Reproduce and validate

Source data is MLPCiv [`88b5f587`](https://github.com/SuperXANA/MLPCiv/commit/88b5f5873016bded54011abb09ee8744b043d99e). The unmodified splitter and schema come from AdvCiv [`4abfc226`](https://github.com/SuperXANA/AdvCiv/commit/4abfc2264de6ffb1440692aa931cda721a9e4f0e).

From this repository, with `../AdvCiv` checked out at that exact commit:

```sh
work=$(mktemp -d)
mkdir "$work/out"
git show 88b5f5873016bded54011abb09ee8744b043d99e:Assets/XML/Civilizations/CIV4LeaderHeadInfos.xml > "$work/CIV4LeaderHeadInfos.xml"
python3 ../AdvCiv/Tools/SplitLeaderPersonalities.py "$work/CIV4LeaderHeadInfos.xml" --out-dir "$work/out"
cmp "$work/out/CIV4LeaderHeadInfos.xml" Assets/XML/Civilizations/CIV4LeaderHeadInfos.xml
cmp "$work/out/CIV4LeaderPersonalityInfos.xml" Assets/XML/Civilizations/CIV4LeaderPersonalityInfos.xml
```

- All 146 leader records retained their original IDs and order. The splitter moved 8,852 AI elements and preserved all original field values and 1,450 comments. A second run produced byte-identical files.
- All 145 non-default leaders have one matching personality at weight `1`. The defaults record is split into `LEADER_DEFAULTS` and `LEADERPERSONALITY_DEFAULTS`, with no selectable link between them. The legacy inheritance comment above `LEADER_DEFAULTS` was preserved by the splitter. AI defaults now live in the personality file.
- Both migrated XML files and the existing civilization XML passed static element order, cardinality and datatype checks against the feature schema. The upstream C++03 XML-key and weighted-choice fixtures also passed separately.

**Runtime was not tested.** Use the matching feature DLL and its AdvCiv Python and text assets to test in Civilization IV. The old AdvCiv-based DLL cannot read the split format.
