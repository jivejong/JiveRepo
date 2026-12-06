using Dapper;
using Npgsql;

namespace Federation;

static class Database
{
    /// <summary>Opens a pooled connection that is known to work.</summary>
    public static async Task<NpgsqlConnection> OpenCheckedConnectionAsync(this NpgsqlDataSource database)
    {
        var connection = await database.OpenConnectionAsync();
        try
        {
            await connection.ExecuteAsync("SELECT 1");
            return connection;
        }
        catch (NpgsqlException)
        {
            // Npgsql hands out pooled connections unchecked, and a database restart leaves every one of them dead.
            await connection.DisposeAsync();
            database.Clear();
            return await database.OpenConnectionAsync();
        }
    }
}
