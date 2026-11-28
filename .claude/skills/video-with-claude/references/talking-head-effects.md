# קטלוג אפקטים לסרטון של אדם מדבר (מסרטון "20 אפקטים ב-20 שניות, נבנה ע"י Claude")

מקור: סרטון קצר של יוצר אחד (26 שניות, 9:16). הקטלוג נבנה ממה שנאמר ומה שנראה בפריימים. **שמות האפקטים הם של היוצר; ההגדרה "איך בונים" היא הצעת מימוש שלנו ולא נבדקה ברינדור.** היוצר אומר שיש עוד כ-40 אפקטים שלא הוצגו, ולא ידועים לנו.

## מה הסרטון מראה
- צילום אדם מדבר, אנכי. האדם מופרד מהרקע (matte), כך שגרפיקה עוברת **מאחוריו, לפניו ומסביבו**.
- לוח אינדקס ירוק בצד ("IN THIS VIDEO 01/20") שמדגיש בכל רגע את האפקט הנוכחי. בכל ~0.7 שניות אפקט חדש, שם האפקט נאמר בקול.
- בסוף קריאה לפעולה: "Comment EDIT" לקבלת האפקטים.

## 21 האפקטים שנשמעו (לפי הסדר) ומה נראה
| # | שם | מה נראה בפריים |
|---|---|---|
| 1 | Live Cursor | מסגרת בחירה עם ידיות וגודל (למשל 538×727) ומצביע עכבר עם תווית "Claude" (כמו עורך שיתופי) |
| 2 | Clone Row | (נשמע; לא זוהה בפריים) |
| 3 | Day Dial | חוגה מסתובבת עם מספרי ימים על רקע נייר בהיר |
| 4 | Predict Keys | (נשמע; לא זוהה בפריים) |
| 5 | Orbit Ring | אותיות של טקסט שמקיפות את האדם במסלול |
| 6 | Code Body | (נשמע; לא זוהה בפריים) |
| 7 | Post Wall | קיר של פוסטים קטנים ומונה (למשל "day 128", "244 posts") |
| 8 | Letter Dive | (נשמע; לא זוהה בפריים) |
| 9 | Comment Drop | תיבת תגובה ("Add a comment... Post") וכתובית EDIT גדולה, התראת תגובה |
| 10 | Layer Explode | הטקסט "layer" ושכבות שמתפרקות החוצה |
| 11 | Sketch Words | מילה בכתב יד על נייר ("sketch words") עם קו תחתון |
| 12 | Blade Slice | (נשמע; לא זוהה בפריים) |
| 13 | Head Stack | מדבקות/תגיות טקסט שנערמות מעל הראש |
| 14 | Rack Focus | (נשמע; לא זוהה בפריים) |
| 15 | Banknote | האדם מוטבע כתחריט על שטר (עם מספר גדול ושם הקורס) |
| 16 | Voice Note | (נשמע; מדבקה "Voice note" נראית בערימה) |
| 17 | Impact Frame | פורטרט שחור-לבן בסגנון מנגה עם קווי תנופה וטקסט IMPACT |
| 18 | Dolly Zoom | (נשמע; לא זוהה בפריים) |
| 19 | Press Front | דף ראשון של עיתון ("The Daily Reel") עם האדם בתמונה |
| 20 | Paper Tear | (נשמע; לא זוהה בפריים) |
| 21 | Blow Away | האדם מתפוגג/מתפזר |

התמלול הקולי שגה בכמה שמות (למשל "Clone Road", "Day Dial" נשמע כ"Day Dial" נכון, "Predict Keyes"). השמות בטבלה מתוקנים לפי הלוח שבפריימים, ויש בהם אי-ודאות.

## מה לקחת לעבודה שלנו
1. **גרפיקה מאחורי האדם ומולו:** דורש הפרדת נושא (matting). בסקילים שלנו: `hyperframes` (`references/captions.md`) (מתעד matting מקומי), `hyperframes` (`references/overlays.md`) (שכבות גרפיקה על סרטון שלא נגע בו), `media-use` (`remove-background`).
2. **קצב:** אפקט חדש כל ~0.7 שנייה בסרטון הדגמה. זו בחירת יוצר ולא כלל. בסרטון תוכן מקסימום אפקט אחד לרעיון.
3. **תג על המסך שמנווט:** לוח אינדקס מדגיש את הנקודה הנוכחית. אפשר ליישם כאלמנט HTML בקומפוזיציה (סקיל `hyperframes` (`SKILL.md`)).
4. **סגנונות חומר:** נייר/עיתון, שטר, מנגה/הדפס. שימושי כשרוצים "מראה מוחשי" לאדם. מסלול איור: `keyframe-images`.
5. **מיפוי לאוצר המילים שלנו (ראה `SKILL.md`):** Sketch Words ו-Orbit Ring קרובים ל-Stroke Draw וכתיב קינטי; Layer Explode ו-Blow Away קרובים לחלקיקים/Stagger.

## מה לא ידוע (אל תמציא)
כיצד היוצר בנה אותם (כלי, פרומפט, סקיל). המקור לא חושף. כל מימוש חדש דורש בניה ובדיקה.

---

# 15 סגנונות עריכה לסרטון אנכי (מדריך "15 Claude edit styles" של Arcads)

מקור: עמוד אחד של Arcads (חברה מסחרית; המדריך מפרסם את הכלי שלהם ומציע 1,000 קרדיטים חינם ללקוחות חדשים). **הקובץ שקיבלנו מכיל רק את רשימת הפקודות והתיאורים הקצרים. הסקיל עצמו (`arcads-cut`, "Download the skill") לא נמצא בקובץ, ולא ראינו את תוכנו.** מה שכתוב כאן הוא מה שהעמוד אומר, ללא ידע על המימוש.

תהליך שהעמוד מתאר: קליפ גולמי אחד + פקודת סלאש אחת = עריכה אנכית גמורה. התקנה: לפרוס את ה-zip של הסקיל, לגרור את התיקייה ל-Claude Code ולכתוב "install the arcads-cut skill". פקודה לדוגמה: `/liquid-glass`. הפקודה `/arcads-cut` עם הקליפ והמילה `all` מייצרת את כל הסגנונות. העריכות יוצאות **ללא שמע** ("silent"); כדי לשמור את הקול צריך לכתוב "keep my audio". העמוד אומר שזה בחינם ועובד ב-Claude Code ב-Mac וב-Windows.

| פקודה | תיאור (כפי שנכתב) | הקרוב אצלנו |
|---|---|---|
| `/liquid-glass` | כתוביות ועדשה בסגנון זכוכית | `hyperframes` (`references/captions.md`) |
| `/depth-title` | מילים תלת-ממדיות מאחורי האדם | `hyperframes` (`references/captions.md`), `hyperframes` (`references/overlays.md`) |
| `/kinetic-captions` | כתוביות תלת-ממדיות מילה אחר מילה | `hyperframes` (`references/captions.md`) |
| `/cinematic-trailer` | מראה טריילר קולנועי | `media-use` (grading), `hyperframes` (`references/motion.md`) |
| `/neon-outline` | קו ניאון ושלטים סביב האדם | `hyperframes` (`references/overlays.md`) |
| `/glitch-hud` | HUD עתידני ותקלות | `hyperframes-registry` (גליץ'), `hyperframes` (`references/motion.md`) |
| `/card-flip-3d` | כרטיס תלת-ממדי שמתהפך | `hyperframes` (`references/motion.md`) (Three.js) |
| `/infinite-zoom` | מסגרות בתוך מסגרות | `hyperframes` (`references/motion.md`) (זום) |
| `/ui-depth-reel` | חלונות אפליקציה צפים | `hyperframes` (`references/motion.md`) (UI) |
| `/news-broadcast` | חבילת חדשות מתפרצות | `hyperframes` (`references/motion.md`) (lower-third) |
| `/explainer-panel-reel` | תרשים שלב אחר שלב | `hyperframes` (`references/types/explainer.md`), `hyperframes` (`references/motion.md`) |
| `/swiss-grid` | עיצוב כרזה שוויצרי | `hyperframes` (`references/look.md`) (טיפוגרפיה) |
| `/scrapbook-collage` | קולאז' נייר בסגנון זין | `keyframe-images` (נייר גזור) |
| `/cutout-grid` | רשת פופ-ארט של האדם | `hyperframes` (`references/overlays.md`) |
| `/ranking-format` | ספירה לאחור/דירוג תלת-ממדי | `hyperframes` (`references/motion.md`) (ספירת מספרים) |

## מה לקחת
1. **ברירת מחדל "שקט" היא מלכודת:** העריכות של הכלי יוצאות בלי קול. אצלנו הקול הוא חלק מהתסריט, לכן תמיד לציין במפורש לשמור קול.
2. **מבנה של "פקודה אחת לסגנון":** אפשר לחקות אצלנו בסקילים קטנים לכל סגנון, אבל אין בכך צורך כל עוד `hyperframes` (`references/overlays.md`) ו-`hyperframes` (`references/captions.md`) מכסים את המשפחה. לא נבנה 15 סקילים בלי בקשה.
3. **סגנונות כיוון:** שימושי כרשימת ברירה לשאלת הרפרנס בשלב 0 של `video-with-claude` ("איזה מהמראות האלה?").

## מה לא ידוע
תוכן הסקיל `arcads-cut`. כדי ללמוד ממנו צריך להוריד אותו מ-Arcads ולשלוח אותו (zip). אל תתקין סקיל מ-zip חיצוני בלי לקרוא אותו קודם.
