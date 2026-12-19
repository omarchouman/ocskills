# Lebanese Arabizi

The convention this skill writes in, so that every page it produces spells the same word the
same way. Lebanese Arabizi has no official orthography, so this file is a choice rather than a
standard: `3melet` and `3milit` are both defensible, and both appearing on one page is not.

Read the three rules in `artifact` §4 first. They decide whether the output sounds Lebanese.
This file only decides how it is spelled.

## The digit letters

The digits stand in for Arabic letters that have no Latin equivalent. These five carry almost
all of the load.

| Digit | Arabic | Sounds like | Example |
|---|---|---|---|
| `3` | ع | a tightening in the throat | `3melet`, `3am`, `ma3`, `3arabi` |
| `7` | ح | a hard breathy h | `raye7`, `7elo`, `7ake`, `sa7` |
| `2` | ء and ق | a glottal stop, the catch in "uh-oh" | `so2al`, `2albe`, `2eddem` |
| `kh` | خ | the ch in Bach | `khalas`, `khod`, `akhir` |
| `gh` | غ | a French r | `ghalat`, `shughol` |

`5` for خ and `3'` for غ both appear in the wild. This skill writes `kh` and `gh`, because
they read faster for someone who is new to Arabizi and the page is meant to be readable by
anyone.

The emphatic letters ط ض ص ظ are written plainly as `t`, `d`, `s`, `z`. The digits `6`, `9`
and `8` are used for them in Gulf and Egyptian Arabizi, and a Lebanese reader does not expect
them. ث is `t`, as in `tlete`. ذ is `d`, as in `hayda`.

## The vowel shift

Lebanese raises a long `a` toward `e`, and the spelling follows the speech. This single
pattern is most of what makes a line read as Lebanese rather than as generic Arabizi.

| Not this | This | Arabic |
|---|---|---|
| `jaya` | `jeye` | جاية |
| `kitab` | `kteb` | كتاب |
| `bab` | `beb` | باب |
| `nas` | `nes` | ناس |
| `tamam` | `tamem` | تمام |

A short `a` stays short: `bass`, `ma`, `kamen`.

## Words the page will keep needing

**People and pointing.** `ana`, `enta`, `ente`, `huwe`, `hiye`, `ne7na`, `ento`, `henne`,
`hayda` (this one), `haydi` (this one, feminine), `hawn` (here), `hunik` (there).

**Asking.** `shu` (what), `lesh` (why), `kif` (how), `wen` (where), `emta` (when), `min`
(who), `addesh` (how much).

**Joining.** `bass` (but, or only), `la2anno` (because), `3ashen` (so that), `iza` (if),
`ya3ne` (meaning), `kamen` (also), `hek` (like this), `ba3dein` (then), `awwal shi` (first),
`akhir shi` (last), `metel` (like).

**Doing.** `3melet` (I did), `sewet` (I made), `raye7` (going), `jeye` (coming), `shuf`
(look), `jarreb` (try), `fout` (go in), `tla3` (comes out, or turned out), `nezzel`
(download), `7ott` (put), `khod` (take), `3te` (give), `sar` (became, or happened), `byeshteghel`
(it works), `ma byeshteghel` (it does not work).

**Saying there is or is not.** `fi` (there is), `ma fi` (there is not), `fiyye` (I can),
`ma fiyye` (I cannot), `lezem` (must), `bade` (I want), `ma bade` (I do not want).

**Negating.** `ma` before a verb, `mish` before a noun or an adjective. `ma 3melet` (I did
not do), `mish tamem` (not fine).

**Continuous.** `3am` before the verb: `3am yeshteghel` (it is working), `3am 2ejrob` (I am
trying).

## What stays in English

Technical vocabulary keeps its English word and takes the Lebanese article `el`: `el API`,
`el database`, `el code`, `el file`, `el link`, `el error`, `el server`, `el bug`, `el test`,
`el deployment`, `el button`, `el report`, `el app`, `el page`.

The test is whether you would say it out loud to a colleague in Beirut. `qa3idat bayanat` for
database is a correct translation of a word nobody uses, and it forces the reader to translate
it back into English to understand it, which is the opposite of the point.

Numbers, units, commands, file paths, product names and code stay exactly as they are in both
views, and carry no language tag at all.

## Transliterated MSA, which is the failure to avoid

Each of these is readable and none of them is something a Lebanese person says.

| Not this | This | Means |
|---|---|---|
| `sa-adhhab` | `raye7` | going |
| `fa3altu` | `3melet` | I did |
| `qadim` | `jeye` | coming |
| `hadha` | `hayda` | this |
| `limadha` | `lesh` | why |
| `kayfa` | `kif` | how |
| `yumkinuni` | `fiyye` | I can |
| `yajibu` | `lezem` | must |
| `al-qisas` | `el osas` | the stories |
| `laysa` | `mish` | is not |

## Worked pairs

Plain English above, Arabizi below. Note that the Arabizi is not clause for clause: it says
the same thing the way it would be said.

> **EN** Open the file and look at the first line.
> **AR** Fout 3al file w shuf awwal satr.

> **EN** This does not work because the key is missing.
> **AR** Hayda ma byeshteghel la2anno el key mish mawjoud.

> **EN** I ran the test three times and it passed every time.
> **AR** 3melet el test tlet marrat w kell marra tle3 tamem.

> **EN** First install it, then run it, then check the output.
> **AR** Awwal shi nazzlo, ba3dein shagghlo, w ba3dein shuf el output.

> **EN** You can fix this later. Nothing breaks if you leave it.
> **AR** Fiyyak tzabbeto ba3dein. Ma fi shi byekhrab iza tarakto.

> **EN** Anyone with an account can read anyone else's invoices.
> **AR** Ay 7ada 3endo account fiyyo ye2ra el invoices taba3 ghayro.

## The page's own glossary

Where a page leans on a digit letter or coins a term, it carries two or three lines in the
Arabizi view only, so a reader who has not seen Arabizi before is not decoding and reading at
the same time. Keep it short: a glossary longer than the section it serves is a sign the
writing needed simplifying instead.

```html
<aside lang="ar-Latn-LB" class="glossary">
  <p><b>3</b> = ع &middot; <b>7</b> = ح &middot; <b>2</b> = hamza</p>
  <p>Kell kelme teknolojiye tre2it bel English, metel <code>el API</code> w <code>el database</code>.</p>
</aside>
```

A word this file does not carry gets added to that glossary rather than spelled differently in
two places, and if the page needs it more than once, add it here afterwards so the next page
spells it the same way.
