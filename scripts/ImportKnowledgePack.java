import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.lingshu.entity.KnowledgeChunk;
import com.lingshu.service.impl.LocalKnowledgeEmbeddingService;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.*;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class ImportKnowledgePack {

    public static void main(String[] args) throws Exception {
        if (args.length < 7) {
            System.err.println("Usage: <jdbcUrl> <username> <password> <documents.json> <chunks.json> <examples.json> <modeLabel>");
            System.exit(2);
        }

        String jdbcUrl = args[0];
        String username = args[1];
        String password = args[2];
        Path documentsPath = Path.of(args[3]);
        Path chunksPath = Path.of(args[4]);
        Path examplesPath = Path.of(args[5]);
        String modeLabel = args[6];

        ObjectMapper objectMapper = new ObjectMapper()
                .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
        LocalKnowledgeEmbeddingService embeddingService = new LocalKnowledgeEmbeddingService(objectMapper);

        List<PackKnowledgeDocument> documents = readList(objectMapper, documentsPath, new TypeReference<List<PackKnowledgeDocument>>() {});
        List<PackKnowledgeChunk> chunks = readList(objectMapper, chunksPath, new TypeReference<List<PackKnowledgeChunk>>() {});
        List<PackExcellentAnswerExample> examples = readList(objectMapper, examplesPath, new TypeReference<List<PackExcellentAnswerExample>>() {});

        Class.forName("com.mysql.cj.jdbc.Driver");

        try (Connection connection = DriverManager.getConnection(jdbcUrl, username, password)) {
            connection.setAutoCommit(false);
            try {
                Map<Long, Long> importedDocumentMap = new HashMap<>();
                int createdDocuments = 0;
                int updatedDocuments = 0;
                int createdChunks = 0;
                int updatedChunks = 0;
                int createdExamples = 0;
                int updatedExamples = 0;

                for (PackKnowledgeDocument document : documents) {
                    long jobRoleId = resolveJobRoleId(connection, document.jobRoleCode, document.jobRoleId);
                    Long existingId = findDocumentIdByTitle(connection, document.title);
                    if (existingId == null) {
                        long id = insertDocument(connection, objectMapper, document, jobRoleId);
                        importedDocumentMap.put(document.id, id);
                        createdDocuments++;
                    } else {
                        updateDocument(connection, objectMapper, existingId, document, jobRoleId);
                        importedDocumentMap.put(document.id, existingId);
                        updatedDocuments++;
                    }
                }

                for (PackKnowledgeChunk chunk : chunks) {
                    Long documentId = importedDocumentMap.get(chunk.documentId);
                    if (documentId == null) {
                        throw new IllegalStateException("Missing imported document for chunk, documentId=" + chunk.documentId);
                    }
                    long jobRoleId = resolveJobRoleId(connection, chunk.jobRoleCode, chunk.jobRoleId);
                    Long existingId = findChunkId(connection, documentId, chunk.chunkIndex);
                    if (existingId == null) {
                        insertChunk(connection, objectMapper, embeddingService, chunk, documentId, jobRoleId);
                        createdChunks++;
                    } else {
                        updateChunk(connection, objectMapper, embeddingService, existingId, chunk, documentId, jobRoleId);
                        updatedChunks++;
                    }
                }

                for (PackExcellentAnswerExample example : examples) {
                    long jobRoleId = resolveJobRoleId(connection, example.jobRoleCode, example.jobRoleId);
                    Long existingId = findExampleIdByTitle(connection, example.title);
                    if (existingId == null) {
                        insertExample(connection, objectMapper, example, jobRoleId);
                        createdExamples++;
                    } else {
                        updateExample(connection, objectMapper, existingId, example, jobRoleId);
                        updatedExamples++;
                    }
                }

                connection.commit();
                System.out.println("mode=" + modeLabel);
                System.out.println("documentCreated=" + createdDocuments);
                System.out.println("documentUpdated=" + updatedDocuments);
                System.out.println("chunkCreated=" + createdChunks);
                System.out.println("chunkUpdated=" + updatedChunks);
                System.out.println("exampleCreated=" + createdExamples);
                System.out.println("exampleUpdated=" + updatedExamples);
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

    private static long resolveJobRoleId(Connection connection, String jobRoleCode, Long jobRoleId) throws SQLException {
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
        throw new IllegalStateException("Job role not found: " + (jobRoleCode != null ? jobRoleCode : jobRoleId));
    }

    private static Long findDocumentIdByTitle(Connection connection, String title) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement("select id from knowledge_documents where title = ? limit 1")) {
            statement.setString(1, title);
            try (ResultSet resultSet = statement.executeQuery()) {
                return resultSet.next() ? resultSet.getLong("id") : null;
            }
        }
    }

    private static Long findChunkId(Connection connection, long documentId, int chunkIndex) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement("select id from knowledge_chunks where document_id = ? and chunk_index = ? limit 1")) {
            statement.setLong(1, documentId);
            statement.setInt(2, chunkIndex);
            try (ResultSet resultSet = statement.executeQuery()) {
                return resultSet.next() ? resultSet.getLong("id") : null;
            }
        }
    }

    private static Long findExampleIdByTitle(Connection connection, String title) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement("select id from excellent_answer_examples where title = ? limit 1")) {
            statement.setString(1, title);
            try (ResultSet resultSet = statement.executeQuery()) {
                return resultSet.next() ? resultSet.getLong("id") : null;
            }
        }
    }

    private static long insertDocument(Connection connection, ObjectMapper objectMapper, PackKnowledgeDocument document, long jobRoleId) throws Exception {
        String sql = "insert into knowledge_documents (job_role_id, title, doc_type, topic, keywords, applicable_question_types, difficulty_level, recommended_examples, source_type, source_url, content, summary, status, created_at, updated_at) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, now(), now())";
        try (PreparedStatement statement = connection.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
            bindDocument(statement, objectMapper, document, jobRoleId);
            statement.executeUpdate();
            try (ResultSet keys = statement.getGeneratedKeys()) {
                if (keys.next()) {
                    return keys.getLong(1);
                }
            }
        }
        throw new IllegalStateException("Failed to insert knowledge document: " + document.title);
    }

    private static void updateDocument(Connection connection, ObjectMapper objectMapper, long id, PackKnowledgeDocument document, long jobRoleId) throws Exception {
        String sql = "update knowledge_documents set job_role_id = ?, title = ?, doc_type = ?, topic = ?, keywords = ?, applicable_question_types = ?, difficulty_level = ?, recommended_examples = ?, source_type = ?, source_url = ?, content = ?, summary = ?, status = ?, updated_at = now() where id = ?";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            bindDocument(statement, objectMapper, document, jobRoleId);
            statement.setLong(14, id);
            statement.executeUpdate();
        }
    }

    private static void bindDocument(PreparedStatement statement, ObjectMapper objectMapper, PackKnowledgeDocument document, long jobRoleId) throws Exception {
        statement.setLong(1, jobRoleId);
        statement.setString(2, document.title);
        statement.setString(3, upperOrDefault(document.docType, "TECH_NOTE"));
        statement.setString(4, document.topic);
        statement.setString(5, toJson(objectMapper, document.keywords));
        statement.setString(6, toJson(objectMapper, document.applicableQuestionTypes));
        statement.setString(7, upperOrDefault(document.difficultyLevel, "MEDIUM"));
        statement.setString(8, toJson(objectMapper, document.recommendedExamples));
        statement.setString(9, upperOrDefault(document.sourceType, "CURATED"));
        statement.setString(10, document.sourceUrl);
        statement.setString(11, document.content);
        statement.setString(12, document.summary);
        statement.setString(13, upperOrDefault(document.status, "ACTIVE"));
    }

    private static void insertChunk(Connection connection, ObjectMapper objectMapper, LocalKnowledgeEmbeddingService embeddingService, PackKnowledgeChunk chunk, long documentId, long jobRoleId) throws Exception {
        String sql = "insert into knowledge_chunks (document_id, job_role_id, chunk_index, content, summary, keywords, knowledge_points, token_count, embedding_status, embedding_model, created_at, updated_at) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, now(), now())";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            BoundChunk bound = buildBoundChunk(objectMapper, embeddingService, chunk, documentId, jobRoleId);
            bindChunk(statement, bound);
            statement.executeUpdate();
        }
    }

    private static void updateChunk(Connection connection, ObjectMapper objectMapper, LocalKnowledgeEmbeddingService embeddingService, long id, PackKnowledgeChunk chunk, long documentId, long jobRoleId) throws Exception {
        String sql = "update knowledge_chunks set document_id = ?, job_role_id = ?, chunk_index = ?, content = ?, summary = ?, keywords = ?, knowledge_points = ?, token_count = ?, embedding_status = ?, embedding_model = ?, updated_at = now() where id = ?";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            BoundChunk bound = buildBoundChunk(objectMapper, embeddingService, chunk, documentId, jobRoleId);
            bindChunk(statement, bound);
            statement.setLong(11, id);
            statement.executeUpdate();
        }
    }

    private static BoundChunk buildBoundChunk(ObjectMapper objectMapper, LocalKnowledgeEmbeddingService embeddingService, PackKnowledgeChunk chunk, long documentId, long jobRoleId) throws Exception {
        KnowledgeChunk entity = new KnowledgeChunk();
        entity.setDocumentId(documentId);
        entity.setJobRoleId(jobRoleId);
        entity.setChunkIndex(chunk.chunkIndex);
        entity.setContent(chunk.content);
        entity.setSummary(chunk.summary);
        entity.setKeywords(toJson(objectMapper, chunk.keywords));
        entity.setKnowledgePoints(toJson(objectMapper, chunk.knowledgePoints));
        entity.setTokenCount(chunk.tokenCount != null ? chunk.tokenCount : 0);
        embeddingService.applyEmbedding(entity);
        return new BoundChunk(entity);
    }

    private static void bindChunk(PreparedStatement statement, BoundChunk bound) throws SQLException {
        KnowledgeChunk chunk = bound.chunk;
        statement.setLong(1, chunk.getDocumentId());
        statement.setLong(2, chunk.getJobRoleId());
        statement.setInt(3, chunk.getChunkIndex());
        statement.setString(4, chunk.getContent());
        statement.setString(5, chunk.getSummary());
        statement.setString(6, chunk.getKeywords());
        statement.setString(7, chunk.getKnowledgePoints());
        statement.setInt(8, chunk.getTokenCount() != null ? chunk.getTokenCount() : 0);
        statement.setString(9, chunk.getEmbeddingStatus());
        statement.setString(10, chunk.getEmbeddingModel());
    }

    private static void insertExample(Connection connection, ObjectMapper objectMapper, PackExcellentAnswerExample example, long jobRoleId) throws Exception {
        String sql = "insert into excellent_answer_examples (question_id, job_role_id, question_type, topic, question_example, title, answer_content, answer_level, structure_template, highlight_points, created_at, updated_at) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, now(), now())";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            bindExample(statement, objectMapper, example, jobRoleId);
            statement.executeUpdate();
        }
    }

    private static void updateExample(Connection connection, ObjectMapper objectMapper, long id, PackExcellentAnswerExample example, long jobRoleId) throws Exception {
        String sql = "update excellent_answer_examples set question_id = ?, job_role_id = ?, question_type = ?, topic = ?, question_example = ?, title = ?, answer_content = ?, answer_level = ?, structure_template = ?, highlight_points = ?, updated_at = now() where id = ?";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            bindExample(statement, objectMapper, example, jobRoleId);
            statement.setLong(11, id);
            statement.executeUpdate();
        }
    }

    private static void bindExample(PreparedStatement statement, ObjectMapper objectMapper, PackExcellentAnswerExample example, long jobRoleId) throws Exception {
        if (example.questionId == null) {
            statement.setNull(1, Types.BIGINT);
        } else {
            statement.setLong(1, example.questionId);
        }
        statement.setLong(2, jobRoleId);
        statement.setString(3, upperOrDefault(example.questionType, "TECHNICAL"));
        statement.setString(4, example.topic);
        statement.setString(5, example.questionExample);
        statement.setString(6, example.title);
        statement.setString(7, example.answerContent);
        statement.setString(8, upperOrDefault(example.answerLevel, "GOOD"));
        statement.setString(9, example.structureTemplate);
        statement.setString(10, toJson(objectMapper, example.highlightPoints));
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

    private static class BoundChunk {
        private final KnowledgeChunk chunk;

        private BoundChunk(KnowledgeChunk chunk) {
            this.chunk = chunk;
        }
    }

    private static class PackKnowledgeDocument {
        public Long id;
        public Long jobRoleId;
        public String jobRoleCode;
        public String title;
        public String docType;
        public String topic;
        public String content;
        public String summary;
        public List<String> keywords;
        public List<String> applicableQuestionTypes;
        public String difficultyLevel;
        public List<String> recommendedExamples;
        public String sourceType;
        public String sourceUrl;
        public String status;
    }

    private static class PackKnowledgeChunk {
        public Long id;
        public Long documentId;
        public Long jobRoleId;
        public String jobRoleCode;
        public Integer chunkIndex;
        public String content;
        public String summary;
        public List<String> keywords;
        public List<String> knowledgePoints;
        public Integer tokenCount;
    }

    private static class PackExcellentAnswerExample {
        public Long id;
        public Long questionId;
        public Long jobRoleId;
        public String jobRoleCode;
        public String questionType;
        public String topic;
        public String questionExample;
        public String title;
        public String answerContent;
        public String answerLevel;
        public String structureTemplate;
        public List<String> highlightPoints;
    }
}
