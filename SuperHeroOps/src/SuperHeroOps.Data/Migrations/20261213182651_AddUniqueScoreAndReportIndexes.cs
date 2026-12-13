using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace SuperHeroOps.Data.Migrations
{
    /// <inheritdoc />
    public partial class AddUniqueScoreAndReportIndexes : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                DELETE FROM intervention_scores a
                USING intervention_scores b
                WHERE a.id < b.id
                  AND a.community_area_id = b.community_area_id
                  AND a.hero_id = b.hero_id
                  AND a.crime_category = b.crime_category;
                """);

            migrationBuilder.Sql("""
                DELETE FROM hero_reports a
                USING hero_reports b
                WHERE a.id < b.id
                  AND a.community_area_id = b.community_area_id
                  AND a.hero_id = b.hero_id;
                """);

            migrationBuilder.DropIndex(
                name: "ix_intervention_scores_community_area_id_hero_id",
                table: "intervention_scores");

            migrationBuilder.DropIndex(
                name: "ix_hero_reports_community_area_id_hero_id",
                table: "hero_reports");

            migrationBuilder.CreateIndex(
                name: "ix_intervention_scores_community_area_id_hero_id_crime_category",
                table: "intervention_scores",
                columns: new[] { "community_area_id", "hero_id", "crime_category" },
                unique: true);

            migrationBuilder.CreateIndex(
                name: "ix_hero_reports_community_area_id_hero_id",
                table: "hero_reports",
                columns: new[] { "community_area_id", "hero_id" },
                unique: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropIndex(
                name: "ix_intervention_scores_community_area_id_hero_id_crime_category",
                table: "intervention_scores");

            migrationBuilder.DropIndex(
                name: "ix_hero_reports_community_area_id_hero_id",
                table: "hero_reports");

            migrationBuilder.CreateIndex(
                name: "ix_intervention_scores_community_area_id_hero_id",
                table: "intervention_scores",
                columns: new[] { "community_area_id", "hero_id" });

            migrationBuilder.CreateIndex(
                name: "ix_hero_reports_community_area_id_hero_id",
                table: "hero_reports",
                columns: new[] { "community_area_id", "hero_id" });
        }
    }
}
