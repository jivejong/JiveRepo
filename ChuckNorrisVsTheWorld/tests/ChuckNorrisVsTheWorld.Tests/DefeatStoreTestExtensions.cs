using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Tests;

internal static class DefeatStoreTestExtensions
{
    public static Task InsertBatchAsync(this DefeatStore store, IReadOnlyList<DefeatRecord> records) =>
        store.InsertBatchAsync(records, records.Select(_ => new[] { 1f }).ToArray());
}
