import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.lingshu.util.SlugUtil;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.sql.Types;
import java.util.List;
import java.util.Map;

public class ImportQuestionPack {

    public static void main(String[] args) throws Exception {
        if (args.length < 5) {
            System.err.println("Usage: <jdbcUrl> <username> <password> <questions.json> <modeLabel>");
            System.exit(2);
        }

        String jdbcUrl = args[0];
        String username = args[1];
        String password = args[2];
        Path questionsPath = Path.of(args[3]);
        String modeLabel = args[4];

        ObjectMapper objectMapper = new ObjectMapper()
                .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);

        List<PackQuestion> questions = readList(objectMapper, questionsPath, new TypeReference<List<PackQuestion>>() {});

        Class.forName("com.mysql.cj.jdbc.Driver");

        try (Connection connection = DriverManager.getConnection(jdbcUrl, username, password)) {
            connection.setAutoCommit(false);
            try {
                int createdCount = 0;
                int updatedCount = 0;

                for (PackQuestion question : questions) {
                    Long existingId = findQuestionIdByTitle(connection, question.title);
                    Long primaryJobRoleId = resolveJobRoleId(connection, question.primaryJobRoleCode, question.primaryJobRoleId);
                    if (existingId == null) {
                        insertQuestion(connection, objectMapper, question, primaryJobRoleId);
                        createdCount++;
                    } else {
                        updateQuestion(connection, objectMapper, existingId, question, primaryJobRoleId);
                        updatedCount++;
                    }
                }

                connection.commit();
                System.out.println("mode=" + modeLabel);
                System.out.println("questionCreated=" + createdCount);
                System.out.println("questionUpdated=" + updatedCount);
            } catch (Exception ex) {
                connection.rollback();
                throw ex;
            }
        }
    }

    private static <T> List<T> readList(ObjectMapper objectMapper, Path path, TypeReference<List<T>> typeReference) throws IOException {
        String content = Files.readString(path);
        if (!content.isEmpty() && content.charAt(0) == '\uFEFF') {
            content = content.substring(1);
        }
        return objectMapper.readValue(content, typeReference);
    }

    private static Long findQuestionIdByTitle(Connection connection, String title) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement("select id from questions where title = ? limit 1")) {
            statement.setString(1, title);
            try (ResultSet resultSet = statement.executeQuery()) {
                return resultSet.next() ? resultSet.getLong("id") : null;
            }
        }
    }

    private static Long resolveJobRoleId(Connection connection, String jobRoleCode, Long jobRoleId) throws SQLException {
        if (jobRoleCode != null && !jobRoleCode.isBlank()) {
            try (PreparedStatement statement = connection.prepareStatement("select id from job_roles where code = ? limit 1")) {
                statement.setString(1, jobRoleCode.trim());
                try (ResultSet resultSet = statement.executeQuery()) {
                    if (resultSet.next()) {
                        return resultSet.getLong("id");
                    }
                }
            }
        }
        if (jobRoleId != null) {
            try (PreparedStatement statement = connection.prepareStatement("select id from job_roles where id = ? limit 1")) {
                statement.setLong(1, jobRoleId);
                try (ResultSet resultSet = statement.executeQuery()) {
                    if (resultSet.next()) {
                        return resultSet.getLong("id");
                    }
                }
            }
        }
        return null;
    }

    private static void insertQuestion(Connection connection, ObjectMapper objectMapper, PackQuestion question, Long primaryJobRoleId) throws Exception {
        String sql = "insert into questions (" +
                "title, slug, description, question_text, answer_text, difficulty, category_id, question_type, primary_job_role_id, " +
                "skill_dimension_summary, standard_answer_points, common_mistakes, follow_up_prompts, scoring_points, recommended_resources, " +
                "is_for_interview, is_for_practice, interview_frequency, source_type, mark_count, share_count, browse_count, last_browse_time, " +
                "view_count, like_count, key_points, related_questions, metadata, source, submit_count, accept_count, accept_rate, is_visible, " +
                "sort_order, created_by, created_at, updated_at) " +
                "values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, 0, null, 0, 0, ?, ?, ?, ?, 0, 0, 0.00, ?, ?, null, now(), now())";
        try (PreparedStatement statement = connection.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
            bindQuestion(statement, objectMapper, question, primaryJobRoleId, buildUniqueSlug(question.title));
            statement.executeUpdate();
        }
    }

    private static void updateQuestion(Connection connection, ObjectMapper objectMapper, long id, PackQuestion question, Long primaryJobRoleId) throws Exception {
        String sql = "update questions set " +
                "description = ?, question_text = ?, answer_text = ?, difficulty = ?, category_id = ?, question_type = ?, primary_job_role_id = ?, " +
                "skill_dimension_summary = ?, standard_answer_points = ?, common_mistakes = ?, follow_up_prompts = ?, scoring_points = ?, recommended_resources = ?, " +
                "is_for_interview = ?, is_for_practice = ?, interview_frequency = ?, source_type = ?, key_points = ?, related_questions = ?, metadata = ?, " +
                "source = ?, is_visible = ?, sort_order = ?, updated_at = now() where id = ?";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            int index = 1;
            statement.setString(index++, question.description);
            statement.setString(index++, question.questionText);
            statement.setString(index++, question.answerText);
            statement.setString(index++, upperOrDefault(question.difficulty, "MEDIUM"));
            bindNullableLong(statement, index++, question.categoryId);
            statement.setString(index++, upperOrDefault(question.questionType, "TECHNICAL"));
            bindNullableLong(statement, index++, primaryJobRoleId);
            statement.setString(index++, question.skillDimensionSummary);
            statement.setString(index++, toJson(objectMapper, question.standardAnswerPoints));
            statement.setString(index++, toJson(objectMapper, question.commonMistakes));
            statement.setString(index++, toJson(objectMapper, question.followUpPrompts));
            statement.setString(index++, toJson(objectMapper, question.scoringPoints));
            statement.setString(index++, toJson(objectMapper, question.recommendedResources));
            statement.setBoolean(index++, boolOrDefault(question.isForInterview, true));
            statement.setBoolean(index++, boolOrDefault(question.isForPractice, true));
            statement.setInt(index++, intOrDefault(question.interviewFrequency, 0));
            statement.setString(index++, upperOrDefault(question.sourceType, "CURATED"));
            statement.setString(index++, toJson(objectMapper, question.keyPoints));
            statement.setString(index++, toJson(objectMapper, question.relatedQuestionIds));
            statement.setString(index++, toJson(objectMapper, question.metadata));
            statement.setString(index++, sourceOrDefault(question.sourceType));
            statement.setBoolean(index++, boolOrDefault(question.isVisible, true));
            statement.setInt(index++, intOrDefault(question.sortOrder, 0));
            statement.setLong(index, id);
            statement.executeUpdate();
        }
    }

    private static void bindQuestion(PreparedStatement statement, ObjectMapper objectMapper, PackQuestion question, Long primaryJobRoleId, String slug) throws Exception {
        int index = 1;
        statement.setString(index++, question.title);
        statement.setString(index++, slug);
        statement.setString(index++, question.description);
        statement.setString(index++, question.questionText);
        statement.setString(index++, question.answerText);
        statement.setString(index++, upperOrDefault(question.difficulty, "MEDIUM"));
        bindNullableLong(statement, index++, question.categoryId);
        statement.setString(index++, upperOrDefault(question.questionType, "TECHNICAL"));
        bindNullableLong(statement, index++, primaryJobRoleId);
        statement.setString(index++, question.skillDimensionSummary);
        statement.setString(index++, toJson(objectMapper, question.standardAnswerPoints));
        statement.setString(index++, toJson(objectMapper, question.commonMistakes));
        statement.setString(index++, toJson(objectMapper, question.followUpPrompts));
        statement.setString(index++, toJson(objectMapper, question.scoringPoints));
        statement.setString(index++, toJson(objectMapper, question.recommendedResources));
        statement.setBoolean(index++, boolOrDefault(question.isForInterview, true));
        statement.setBoolean(index++, boolOrDefault(question.isForPractice, true));
        statement.setInt(index++, intOrDefault(question.interviewFrequency, 0));
        statement.setString(index++, upperOrDefault(question.sourceType, "CURATED"));
        statement.setString(index++, toJson(objectMapper, question.keyPoints));
        statement.setString(index++, toJson(objectMapper, question.relatedQuestionIds));
        statement.setString(index++, toJson(objectMapper, question.metadata));
        statement.setString(index++, sourceOrDefault(question.sourceType));
        statement.setBoolean(index++, boolOrDefault(question.isVisible, true));
        statement.setInt(index, intOrDefault(question.sortOrder, 0));
    }

    private static String buildUniqueSlug(String title) {
        String slug = SlugUtil.generateQuestionSlug(title);
        if (slug == null || slug.isBlank()) {
            return "question-" + System.currentTimeMillis();
        }
        return slug;
    }

    private static void bindNullableLong(PreparedStatement statement, int index, Long value) throws SQLException {
        if (value == null) {
            statement.setNull(index, Types.BIGINT);
        } else {
            statement.setLong(index, value);
        }
    }

    private static String toJson(ObjectMapper objectMapper, Object value) throws Exception {
        return value == null ? null : objectMapper.writeValueAsString(value);
    }

    private static String upperOrDefault(String value, String fallback) {
        if (value == null || value.isBlank()) {
            return fallback;
        }
        return value.trim().toUpperCase();
    }

    private static boolean boolOrDefault(Boolean value, boolean fallback) {
        return value != null ? value : fallback;
    }

    private static int intOrDefault(Integer value, int fallback) {
        return value != null ? value : fallback;
    }

    private static String sourceOrDefault(String sourceType) {
        if (sourceType == null || sourceType.isBlank()) {
            return "ADMIN";
        }
        return sourceType.trim().toUpperCase();
    }

    private static class PackQuestion {
        public String title;
        public String description;
        public String questionText;
        public String answerText;
        public String difficulty;
        public Long categoryId;
        public String questionType;
        public Long primaryJobRoleId;
        public String primaryJobRoleCode;
        public String skillDimensionSummary;
        public List<String> keywords;
        public List<Object> keyPoints;
        public List<String> standardAnswerPoints;
        public List<String> commonMistakes;
        public List<String> followUpPrompts;
        public List<String> scoringPoints;
        public List<String> recommendedResources;
        public List<String> tags;
        public List<Long> relatedQuestionIds;
        public Map<String, Object> metadata;
        public Boolean isForInterview;
        public Boolean isForPractice;
        public Integer interviewFrequency;
        public String sourceType;
        public Boolean isVisible;
        public Integer sortOrder;
    }
}
