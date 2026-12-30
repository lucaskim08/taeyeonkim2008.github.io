"""Write test.csv, explanations.csv and planted.csv.

Every question, person and place here is invented for this demo.
The 20 rows start out clean. Five errors are then planted in explanations.csv,
plus a few harmless typing differences that the checker should ignore.
planted.csv is the answer key. Only score.py reads it; check.py never does.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent

# id, correct letter, passage, question, [A, B, C, D], explanation
QUESTIONS = [
    ("Q01", "A",
     "Marisol Quennell's early clay bowls were plain and sturdy, made for daily use. Her later pieces, by contrast, are so ______ that museum staff move them only with padded gloves, for fear the thin rims will crack.",
     "Which word best fits the blank?",
     ["fragile", "costly", "familiar", "colorful"],
     "The staff use padded gloves because the thin rims might crack, so the blank needs a word that means easily broken. \"Fragile\" means easily broken, and it contrasts with the \"sturdy\" early bowls. "
     "Choice B is incorrect because the passage never mentions price; the gloves are there to prevent cracks. "
     "Choice C is incorrect because being well known would not make the rims likely to crack. "
     "Choice D is incorrect because the passage says nothing about color, and color would not explain the careful handling."),

    ("Q02", "C",
     "The new seawall in Port Ansley did not stop the flooding, but it did ______ the damage: only three homes took on water, down from forty the year before.",
     "Which word best fits the blank?",
     ["conceal", "predict", "mitigate", "repeat"],
     "\"Mitigate\" means to make something less severe. The wall did not stop the flooding, but the number of flooded homes fell from forty to three, so the damage was reduced. "
     "Choice A is incorrect because the wall did not hide the damage; the passage counts the flooded homes openly. "
     "Choice B is incorrect because a wall does not forecast damage, and the passage describes what happened, not a forecast. "
     "Choice D is incorrect because the damage was much smaller than the year before, so it was not repeated."),

    ("Q03", "B",
     "When reporters asked about the failed bridge test, engineer Tobias Wrenfield was ______. He listed every mistake his team had made and called the result \"our fault, start to finish.\"",
     "Which word best fits the blank?",
     ["evasive", "candid", "puzzled", "boastful"],
     "\"Candid\" means honest and direct. Wrenfield listed every mistake and accepted the blame, which is an honest and direct response. "
     "Choice A is incorrect because an evasive person avoids answering, and Wrenfield answered fully. "
     "Choice C is incorrect because he knew exactly what had gone wrong, so he was not confused. "
     "Choice D is incorrect because he admitted fault instead of bragging."),

    ("Q04", "C",
     "Baker Ilse Droven planned to sell her rye loaves only on weekends. ______ demand grew so quickly that by spring she was baking them every morning.",
     "Which transition best fits the blank?",
     ["Similarly,", "For example,", "However,", "In other words,"],
     "The first sentence gives Droven's plan, and the second says that something different happened. \"However\" signals that contrast. "
     "Choice A is incorrect because baking every morning is not similar to baking only on weekends. "
     "Choice B is incorrect because the second sentence is not an example of the weekend plan. "
     "Choice D is incorrect because the second sentence adds new information and does not restate the first."),

    ("Q05", "B",
     "The footpath to Corlin Falls crosses a stream that floods every April. ______ park staff close the path that month and reopen it in May.",
     "Which transition best fits the blank?",
     ["Nevertheless,", "As a result,", "Likewise,", "For instance,"],
     "The April flooding is the reason that staff close the path, so the blank needs a cause-and-effect transition. \"As a result\" shows that the closing follows from the flooding. "
     "Choice A is incorrect because closing a flooded path is what we would expect, not a surprise or contrast. "
     "Choice C is incorrect because the two sentences do not describe similar things. "
     "Choice D is incorrect because closing the path is an effect of the flooding, not an example of it."),

    ("Q06", "B",
     "The lighthouse at Pell Point no longer has a ______ lamp is switched on by a sensor at dusk.",
     "Which choice completes the sentence correctly in standard written English?",
     ["keeper, its", "keeper; its", "keeper its", "keeper, it's"],
     "The words before and after the blank form two complete sentences, and a semicolon can join two complete sentences. \"Its\" is the possessive form, which is needed to show that the lamp belongs to the lighthouse. "
     "Choice A is incorrect because a comma alone cannot join two complete sentences. "
     "Choice C is incorrect because it runs the two sentences together with no punctuation. "
     "Choice D is incorrect because \"it's\" means \"it is,\" and a comma alone cannot join two complete sentences."),

    ("Q07", "D",
     "The collection of hand-drawn maps, which fills three rooms of the Ostrander Library, ______ open to visitors on Fridays.",
     "Which choice completes the sentence correctly in standard written English?",
     ["are", "were", "have been", "is"],
     "The subject is \"collection,\" which is singular, so the verb must be singular. \"Is\" is singular and agrees with \"collection.\" "
     "Choice A is incorrect because \"are\" is plural; it matches \"maps,\" which is not the subject. "
     "Choice B is incorrect because \"were\" is plural and does not agree with \"collection.\" "
     "Choice C is incorrect because \"have been\" is plural and does not agree with \"collection.\""),

    ("Q08", "C",
     "Renata Fiskerton, ______ designed the town's footbridge in 2011, still walks across it on her way to work.",
     "Which choice completes the sentence correctly in standard written English?",
     ["whom", "which", "who", "whose"],
     "The blank needs a pronoun that refers to a person and acts as the subject of \"designed.\" \"Who\" does both. "
     "Choice A is incorrect because \"whom\" is an object form and cannot be the subject of \"designed.\" "
     "Choice B is incorrect because \"which\" refers to things, not to a person. "
     "Choice D is incorrect because \"whose\" shows possession and would need a noun right after it."),

    ("Q09", "B",
     "The tool library in Varney Hollow began with nine donated hammers and a borrowed shed. Members soon noticed something they had not planned for: people who came for a drill stayed to trade repair tips, and neighbors who had never met began fixing one another's porches. The shed still lends tools, but most members now say they come for the company.",
     "Which choice best states the main idea of the passage?",
     ["The tool library owns more hammers than any other kind of tool.",
      "The tool library became a place for neighbors to connect as well as a place to borrow tools.",
      "The tool library closed because members stopped borrowing tools.",
      "The tool library was founded to introduce neighbors to one another."],
     "The passage starts with a shed that lends tools and then shows neighbors trading tips, helping one another, and coming \"for the company.\" The main idea is that the library became a social place while it kept lending tools. "
     "Choice A is incorrect because the passage mentions hammers only as a starting detail and never compares them with other tools. "
     "Choice C is incorrect because the passage says the shed still lends tools. "
     "Choice D is incorrect because the social side was something members \"had not planned for,\" so it was not the reason for founding the library."),

    ("Q10", "B",
     "A gardener in Tullbrook planted seeds from one packet in three soils and gave them all the same water and light. The seeds in sandy soil sprouted in 9 days, the seeds in clay soil sprouted in 14 days, and the seeds in an even mix of the two sprouted in 11 days.",
     "Which conclusion do the gardener's results best support?",
     ["Clay soil holds more water than sandy soil does.",
      "In this test, seeds sprouted sooner in soil that contained more sand.",
      "The seeds did not need light in order to sprout.",
      "The mixed soil produced the tallest plants."],
     "The soil with the most sand had the shortest wait (9 days), the even mix came next (11 days), and the clay had the longest wait (14 days). So the seeds sprouted sooner when there was more sand. "
     "Choice A is incorrect because the gardener did not measure how much water each soil held. "
     "Choice C is incorrect because all the seeds got the same light, so the test cannot show what happens without it. "
     "Choice D is incorrect because the results give sprouting times, not plant heights."),

    ("Q11", "D",
     "Nurses on the night shift at Arbor Lane Clinic were offered two break rooms: one bright room with a television and one dim, silent room. Before the trial, most of them said they would use the bright room. Over the next six weeks, however, the dim room was full on most nights, while the bright room sat nearly empty. This suggests that many of the nurses ______",
     "Which choice most logically completes the passage?",
     ["disliked working at night.",
      "were not allowed to use the bright room.",
      "preferred to take their breaks outdoors.",
      "misjudged in advance which room they would prefer."],
     "Most nurses said they would use the bright room, but most of them ended up in the dim one. Their prediction did not match what they did, so many of them misjudged their own preference. "
     "Choice A is incorrect because the passage describes break rooms and says nothing about how the nurses felt about night work. "
     "Choice B is incorrect because the nurses were offered both rooms. "
     "Choice C is incorrect because the passage never mentions breaks taken outdoors, and the dim room was full on most nights."),

    ("Q12", "A",
     "Historian Odell Krayborn claims that the street market in the town of Senlow was run mainly by women during the 1840s.",
     "Which finding, if true, would most strongly support Krayborn's claim?",
     ["Stall permits from the 1840s name women as the holders of 61 of the market's 80 stalls.",
      "Records show that the market sold more cloth than food in the 1840s.",
      "Several men wrote letters in the 1840s that complained about the market's prices.",
      "The market's main gate was repainted in 1846."],
     "The claim is about who ran the market. Permits that name women as the holders of 61 of 80 stalls show directly that women were in charge of most of it. "
     "Choice B is incorrect because what the market sold does not show who ran it. "
     "Choice C is incorrect because complaints from men about prices do not show who ran the stalls. "
     "Choice D is incorrect because repainting a gate has nothing to do with who ran the market."),

    ("Q13", "D",
     "Many people assume that crows gather at the Dunmore Flats landfill only for food. Biologist Petra Lindqvale watched the site for a year and noticed that the crows often arrived after the scraps had been buried for the day. She now thinks that the warm ground draws them there in winter.",
     "What is the main purpose of the first sentence?",
     ["To describe how Lindqvale collected her data",
      "To present the conclusion that Lindqvale reached",
      "To explain how a landfill buries its waste",
      "To state a common belief that the rest of the passage questions"],
     "The first sentence says what \"many people assume,\" which is that the crows come only for food. The rest of the passage gives evidence against that idea, because the crows often arrive after the food is buried. "
     "Choice A is incorrect because the way Lindqvale studied the crows appears in the second sentence, not the first. "
     "Choice B is incorrect because her conclusion, that warm ground draws the crows, comes in the last sentence. "
     "Choice C is incorrect because the first sentence does not describe how waste is buried."),

    ("Q14", "D",
     "A student has taken these notes:\n- The Halden Kite Festival was first held in 1987.\n- It takes place on a beach in the town of Merrowby.\n- In its first year, 40 people attended.\n- In 2023, about 9,000 people attended.",
     "The student wants to show how much the festival has grown. Which choice best meets that goal?",
     ["The Halden Kite Festival, first held in 1987, takes place in Merrowby.",
      "About 9,000 people went to a beach in Merrowby for the Halden Kite Festival in 2023.",
      "The Halden Kite Festival is a yearly event held on a beach in the town of Merrowby.",
      "The Halden Kite Festival drew 40 people in 1987 and about 9,000 people in 2023."],
     "To show growth, the sentence has to compare an early number with a later one. This choice gives both: 40 people in 1987 and about 9,000 in 2023. "
     "Choice A is incorrect because it gives no attendance numbers at all. "
     "Choice B is incorrect because it gives only the 2023 number, so the reader cannot see any change. "
     "Choice C is incorrect because it describes where the festival is held and not how it has grown."),

    ("Q15", "B",
     "The Wickett Street Theater raised its ticket price from $8 to $12 last fall. The manager expected smaller crowds. Instead, average attendance rose from 90 to 110 people a night. In a survey, many newcomers said they had assumed that the cheaper shows were amateur productions.",
     "Based on the passage, which choice best explains the rise in attendance?",
     ["The theater began to stage longer plays.",
      "The higher price made the shows seem more professional to some people.",
      "The theater gave free tickets to newcomers.",
      "Other theaters in the area closed that fall."],
     "Many newcomers had thought the $8 shows were amateur productions. When the price rose to $12, that impression changed, and more people came. "
     "Choice A is incorrect because the passage says nothing about the length of the plays. "
     "Choice C is incorrect because the passage says the price went up to $12 and never mentions free tickets. "
     "Choice D is incorrect because the passage does not mention any other theaters."),

    ("Q16", "C",
     "By the time the rescue boat reached the island, the campers ______ a signal fire and gathered enough dry wood for the night.",
     "Which choice completes the sentence correctly in standard written English?",
     ["build", "will build", "had built", "are building"],
     "The boat \"reached\" the island in the past, and the campers finished the fire before that. The past perfect \"had built\" shows that one past action was finished before another. "
     "Choice A is incorrect because \"build\" is in the present tense and the events are in the past. "
     "Choice B is incorrect because \"will build\" is in the future tense and the fire was already built. "
     "Choice D is incorrect because \"are building\" describes an action happening now, not a finished past action."),

    ("Q17", "A",
     "Because only four of the thirty soil samples had been tested, the research team called its findings ______ and promised a full report once the rest were done.",
     "Which word best fits the blank?",
     ["tentative", "thrilling", "secret", "universal"],
     "\"Tentative\" means not final or certain. With 26 samples still untested, the team could not be sure of its findings, so it called them tentative. "
     "Choice B is incorrect because the passage gives no sign that the team was excited. "
     "Choice C is incorrect because the team shared its findings and promised a full report. "
     "Choice D is incorrect because findings from four samples cannot be said to apply everywhere."),

    ("Q18", "D",
     "Text 1: Critic Anselm Roebury argues that murals belong outdoors. A wall that anyone can pass, he says, lets art reach people who would never enter a gallery.\nText 2: Painter Juno Takemarsh agrees that murals reach wide audiences, but she points out that rain and sun ruin them within a decade. She paints hers inside train stations, where crowds pass by and the weather can't reach the paint.",
     "Based on the texts, how would Takemarsh most likely respond to Roebury's argument?",
     ["By claiming that sun and rain make murals more beautiful",
      "By insisting that murals should be shown only in galleries",
      "By denying that murals can reach people who avoid galleries",
      "By agreeing that public access matters but questioning the outdoor setting"],
     "Takemarsh agrees with Roebury that murals reach wide audiences, but she says weather ruins outdoor murals and paints hers inside train stations. So she shares his goal of public access and questions the outdoor setting. "
     "Choice A is incorrect because she says that rain and sun ruin murals. "
     "Choice B is incorrect because she paints in train stations, not galleries. "
     "Choice C is incorrect because she agrees that murals reach wide audiences."),

    ("Q19", "C",
     "All eleven of the ______ uniforms were delivered a week late, so the team wore plain shirts to its first match.",
     "Which choice completes the sentence correctly in standard written English?",
     ["players", "player's", "players'", "players's"],
     "The uniforms belong to a whole team of players, so the blank needs a plural possessive. For a plural noun that ends in \"s,\" the apostrophe goes after the \"s\": \"players'.\" "
     "Choice A is incorrect because \"players\" is plural but not possessive. "
     "Choice B is incorrect because \"player's\" refers to only one player, and the uniforms belong to the team. "
     "Choice D is incorrect because a plural noun that already ends in \"s\" takes only an apostrophe, not another \"s.\""),

    ("Q20", "A",
     "The bicycle repair kit holds three ______ a wrench, a roll of tape, and a spare valve.",
     "Which choice completes the sentence correctly in standard written English?",
     ["items:", "items;", "items", "items,"],
     "The words before the blank and the word \"items\" form a complete sentence, and a list of those items follows. A colon is the correct way to introduce a list after a complete sentence. "
     "Choice B is incorrect because a semicolon should be followed by a complete sentence here, and the list is not one. "
     "Choice C is incorrect because it leaves no punctuation between \"items\" and the list. "
     "Choice D is incorrect because a comma makes the list look like it continues the sentence and does not clearly introduce it."),
]


def swap(row, find, new):
    """Replace text in an explanation, and fail loudly if it isn't there."""
    assert find in row["explanation"], find
    row["explanation"] = row["explanation"].replace(find, new)


def plant(rows):
    """Plant the five errors and return the answer key."""
    # 1. Mismatched passage: an older draft with a different number.
    r = rows["Q09"]
    assert "nine donated hammers" in r["passage"]
    r["passage"] = r["passage"].replace("nine donated hammers", "twelve donated hammers")

    # 2. Swapped choices: C and D trade places.
    r = rows["Q12"]
    r["choice_c"], r["choice_d"] = r["choice_d"], r["choice_c"]

    # 3. Explanation defends B, but the correct answer is D.
    rows["Q13"]["explanation"] = (
        "The first sentence tells the reader what the study found, which is that crows gather at the landfill for food. The later sentences then describe how Lindqvale reached that conclusion. "
        "Choice A is incorrect because the way Lindqvale studied the crows appears in the second sentence, not the first. "
        "Choice C is incorrect because the first sentence does not describe how waste is buried. "
        "Choice D is incorrect because the passage supports the idea in the first sentence and does not question it.")

    # 4. Missing choice: D is blank.
    rows["Q16"]["choice_d"] = ""

    # 5. Wrong definition of the correct word.
    swap(rows["Q02"], "means to make something less severe", "means to get rid of something completely")

    return [("Q02", "wrong definition"), ("Q09", "mismatched passage"), ("Q12", "swapped choices"),
            ("Q13", "explanation defends the wrong answer"), ("Q16", "missing choice")]


def add_harmless_differences(rows):
    """Typing differences on clean rows. Flagging any of these is a false alarm."""
    r = rows["Q03"]  # curly quotation marks
    r["passage"] = r["passage"].replace('"our', "\u201cour").replace('finish."', "finish.\u201d")
    rows["Q05"]["passage"] = rows["Q05"]["passage"].replace(". ", ".  ") + " "  # extra spaces
    rows["Q06"]["choice_d"] = "keeper, it\u2019s"  # curly apostrophe
    rows["Q14"]["passage"] = rows["Q14"]["passage"].replace("\n", "\r\n")  # Windows line breaks


def write(name, header, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    choice_cols = ["choice_a", "choice_b", "choice_c", "choice_d"]
    write("test.csv", ["id", "passage", "question", *choice_cols, "correct_answer"],
          [[qid, passage, question, *choices, correct]
           for qid, correct, passage, question, choices, _ in QUESTIONS])

    rows = {qid: {"id": qid, "passage": passage, **dict(zip(choice_cols, choices)), "explanation": explanation}
            for qid, _, passage, _, choices, explanation in QUESTIONS}
    planted = plant(rows)
    add_harmless_differences(rows)
    header = ["id", "passage", *choice_cols, "explanation"]
    write("explanations.csv", header, [[r[c] for c in header] for r in rows.values()])
    write("planted.csv", ["id", "error"], planted)
    print(f"Wrote {len(QUESTIONS)} questions, {len(planted)} planted errors.")


if __name__ == "__main__":
    main()
