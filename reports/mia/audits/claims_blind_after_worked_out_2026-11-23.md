# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 166 | 13 | 1 | 92.7% |
| claims (reader) | 120 | 118 | 2 | 0 | 98.3% |

## Rows not marked right

- `CL16` claims (model), wrong: object missing: the promise 'he will do anything in his power to protect Mitty and them' (to Nanachi) — `["Belaf", "920871af5f51a5d1fded0da13549bc3c74bf8b351ceaae503f9bc3ed1e64b0f3", "Belaf", "promises", null]`
- `CL21` claims (model), wrong: object missing: that the Failed Umbra Hands have dripping diarrhea — `["Failed Umbra Hands", "4a0bb00f7143e244a653516985e5e8cac68428cf9f50600665fbc2dfe6ace83f", "Reg", "noted", null]`
- `CL40` claims (model), wrong: object missing: tells Vueko (that Faputa gave him the parts) — `["Vueko", "4bf13bfd48e226501acf970c9dd8096f27d594f0dc235c56f429b012d12c3fdb", "Reg", "tells her", null]`
- `CL57` claims (model), wrong: object missing: that he would be in real trouble now — `["Made in Abyss Chapter 056", "ed6f2a7913fd5b051c8f59c3fd10ffc6b4ff421e0e39e7bece193924e811d972", "Wazukyan", "assumes", null]`
- `CL86` claims (model), wrong: predicate cut: 'This makes Moogie a bit nostalgic' — `["Made in Abyss Chapter 052", "185da8adee5ae481c6ccde71cef5a285fceb423227d0f0465a6d2476c648ec01", "This", "makes", "Moogie"]`
- `CL93` claims (model), wrong: object missing: asked if he thinks it might be a 'Nest' — `["Cravagli", "3b9f663afae1d1d8a14f98cc5360cc7eda5973bea119320f38aba2eeb24bd7c6", "Cravagli", "is asked", null]`
- `CL97` claims (reader), wrong: wrong one: 'they' here is Nanachi (lines 5-6), not the party — `["Made in Abyss Chapter 063", "0517ef6c29269b1f48ba59426ebc451153f72c3f223654b27f948c5559ac1a7f", "Hello Abyss", "speculate", "that somebody might have set up a`
- `CL105` claims (model), wrong: object missing: line names what she says ("there's quite a lot") — `["Srajo", "3402e69830f679655689a9c20b267397f63063eb954acf56c5b46fd449d1fd5c", "Riko", "says", null]`
- `CL107` claims (model), wrong: object missing: line names what she points out (souls do not exist outside the Abyss...) — `["Srajo", "a77a13e87b830d5515a8d46be47f67ed941858fe29fb3cb6fc2d3d8e3e47b644", "Srajo", "points out", null]`
- `CL120` claims (model), unsure: passage does not settle who was dissecting the animal (Bondrewd or Prushka) — `["Prushka", "c56f9930e00483f0bc0e4d74bcad2430f4590f530b7804c80d8b098cddee4014", "Prushka", "dissecting", "an animal"]`
- `CL139` claims (model), wrong: wrong one: the "she" asking for more before being called away is Ozen, not Lyza — `["Torka", "663815a35ff83ce1bdade10c360d3b3ed66d795a52cee3e7f9f81b1b3b560e87", "Lyza", "was called away", null]`
- `CL142` claims (model), wrong: not said: leaving after 30 hours is only stated as a plan/decision in this line — `["Made in Abyss Chapter 073", "7fc954503f180f543138b985a5743451835fcce21ac601d7073ab45d69f6a3e9", "Srajo", "will leave after 30 hours", null]`
- `CL196` claims (reader), wrong: wrong one: "she" is the Girl-type in Reg's memory, not Human-like Silhouette; object (Reg) also missing — `["Made in Abyss Chapter 070", "e6b65f2843ba7746a48a92e715c413a490aded9c684b663a5665d0f2b0e8a3a3", "Human-like Silhouette", "demanding that he look her in the ey`
- `CL219` claims (model), wrong: predicate "does" stands for follows; should be Nanachi | follows | Majikaja — `["Made in Abyss Chapter 040", "d974a75ecef3e225ef8819666a6edc474f2681b5a71250ab9f64e4582f804f14", "Nanachi", "does", null]`
- `CL233` claims (model), wrong: object is pointing word "a new one"; should be a new Delver notebook — `["Made in Abyss Episode 05", "2a6963db3827601a1e24be718010df024db5407c389b27e45a0f02e36c4889ce", "Riko", "pledges to make", "a new one"]`
- `CL267` claims (model), wrong: object missing; line names what he notes: he can see no Special Grade Relics — `["Gallice", "dbd6d136d83d2480e759d349a05eda1ff86a6a71992108cde7afb6e083258795", "Hablog", "notes", null]`
