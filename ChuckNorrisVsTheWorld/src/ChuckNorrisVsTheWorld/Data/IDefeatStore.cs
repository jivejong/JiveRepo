using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Data;

public interface IDefeatStore
{
    Task InitializeAsync();
    Task<int> GetCountAsync();
    Task InsertAsync(DefeatRecord record, float[] embedding);
    Task InsertBatchAsync(IReadOnlyList<DefeatRecord> records, IReadOnlyList<float[]>? embeddings = null);
    Task<IReadOnlyList<CategoryCount>> GetCategoryCountsAsync();
    Task<IReadOnlyList<YearCount>> GetDefeatsByYearAsync();
    Task<IReadOnlyList<BucketCount>> GetTimeToDefeatBucketsAsync();
    Task<ProfileStats> GetProfileStatsAsync();
    Task<IReadOnlyList<DefeatRecord>> GetQualifyingForRebuildAsync();
    Task<IReadOnlyList<DefeatRecord>> GetAllAsync();
    Task<DefeatRecord?> FindByNormalizedNameAsync(string normalizedName);
    Task<DefeatRecord?> FindByIdAsync(int id);
    Task<IReadOnlyList<(int Id, float[] Vector)>> GetAllEmbeddingsAsync();
    Task<int> IncrementChallengeCountAsync(int id);
}
