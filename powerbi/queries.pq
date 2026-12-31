// Two queries for Power BI. In Power BI Desktop: Home > Transform data > New Source > Blank Query,
// then Advanced Editor. Paste ONE query at a time and give it the name shown.

// ---------------------------------------------------------------- Query 1, name it: Survey
let
    Url = "https://raw.githubusercontent.com/Tsukuyomie/Occupational-Insights-Profiling/main/data/survey_clean.csv",
    Source = Csv.Document(Web.Contents(Url), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // Unanswered questions are empty text in a CSV; make them real blanks.
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    WholeNumbers = {"pay_band_order", "pay_low_usd", "pay_high_usd", "pay_usd", "sat_salary",
        "sat_work_life", "sat_coworkers", "sat_management", "sat_promotion", "sat_learning",
        "pay_happiness_order", "difficulty_order", "age", "age_group_order"},
    Numbers = Table.TransformColumnTypes(Blanks, List.Transform(WholeNumbers, each {_, type number}), "en-US"),
    Typed = Table.TransformColumnTypes(Numbers, {{"survey_date", type date}}, "en-US")
in
    Typed

// ---------------------------------------------------------------- Query 2, name it: Satisfaction
// One row per person and topic, so a single chart can compare all six scores.
let
    Source = Table.SelectColumns(Survey, {"response_id", "sat_salary", "sat_work_life", "sat_coworkers",
        "sat_management", "sat_promotion", "sat_learning"}),
    Named = Table.RenameColumns(Source, {{"sat_salary", "Salary"}, {"sat_work_life", "Work-life balance"},
        {"sat_coworkers", "Coworkers"}, {"sat_management", "Management"},
        {"sat_promotion", "Promotion chances"}, {"sat_learning", "Learning new things"}}),
    Unpivoted = Table.UnpivotOtherColumns(Named, {"response_id"}, "topic", "score"),
    Typed = Table.TransformColumnTypes(Unpivoted, {{"score", type number}, {"topic", type text}})
in
    Typed
