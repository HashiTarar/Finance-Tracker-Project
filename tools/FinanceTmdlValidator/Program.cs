using Microsoft.AnalysisServices.Tabular;

if (args.Length != 1)
{
    Console.Error.WriteLine("Usage: FinanceTmdlValidator <semantic-model-definition-folder>");
    return 2;
}
try
{
    var db = TmdlSerializer.DeserializeDatabaseFromFolder(args[0]);
    var model = db.Model;
    var tables = model.Tables.Select(t => t.Name).ToHashSet();
    var required = new[] { "FACT_EXPENSES", "FACT_MONTHLY_BUDGETS", "DIM_DATE", "DIM_MONTH", "DIM_CATEGORY", "DIM_PAYMENT_METHOD" };
    if (required.Any(r => !tables.Contains(r)))
        throw new Exception("Missing required model tables.");
    var measures = model.Tables.Sum(t => t.Measures.Count);
    if (measures < 13)
        throw new Exception($"Missing DAX measures: only {measures} found.");
    if (model.Relationships.Count < 6)
        throw new Exception($"Missing relationships: only {model.Relationships.Count} found.");
    var fact = model.Tables["FACT_EXPENSES"];
    if (fact.Measures["Net Expenses"] == null || fact.Measures["Gross Expenses"] == null)
        throw new Exception("Missing essential net/gross DAX measures.");
    Console.WriteLine($"Microsoft TOM TMDL parser: PASS. Tables={model.Tables.Count}; measures={measures}; relationships={model.Relationships.Count}");
    return 0;
}
catch (Exception ex)
{
    Console.Error.WriteLine(ex);
    return 1;
}
