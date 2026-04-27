import java.io.BufferedReader;
import java.io.IOException;
import java.io.Reader;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

public class JdbcTool {

    public static void main(String[] args) throws Exception {
        if (args.length < 5) {
            System.err.println("Usage:");
            System.err.println("  exec <jdbcUrl> <username> <password> <sqlFile>");
            System.err.println("  query <jdbcUrl> <username> <password> <sql>");
            System.exit(2);
        }

        String mode = args[0];
        String jdbcUrl = args[1];
        String username = args[2];
        String password = args[3];

        Class.forName("com.mysql.cj.jdbc.Driver");

        try (Connection connection = DriverManager.getConnection(jdbcUrl, username, password)) {
            if ("exec".equalsIgnoreCase(mode)) {
                executeSqlFile(connection, Path.of(args[4]));
            } else if ("query".equalsIgnoreCase(mode)) {
                query(connection, args[4]);
            } else {
                throw new IllegalArgumentException("Unknown mode: " + mode);
            }
        }
    }

    private static void executeSqlFile(Connection connection, Path sqlFile) throws IOException, SQLException {
        List<String> statements = parseStatements(Files.newBufferedReader(sqlFile, StandardCharsets.UTF_8));
        int executed = 0;
        try (Statement statement = connection.createStatement()) {
            for (String sql : statements) {
                if (sql.isBlank()) {
                    continue;
                }
                statement.execute(sql);
                executed++;
            }
        }
        System.out.println("executedStatements=" + executed);
    }

    private static void query(Connection connection, String sql) throws SQLException {
        try (Statement statement = connection.createStatement();
             ResultSet resultSet = statement.executeQuery(sql)) {
            ResultSetMetaData metaData = resultSet.getMetaData();
            int columnCount = metaData.getColumnCount();
            while (resultSet.next()) {
                StringBuilder line = new StringBuilder();
                for (int index = 1; index <= columnCount; index++) {
                    if (index > 1) {
                        line.append('\t');
                    }
                    line.append(metaData.getColumnLabel(index)).append('=').append(formatValue(resultSet.getObject(index)));
                }
                System.out.println(line);
            }
        }
    }

    private static String formatValue(Object value) {
        if (value == null) {
            return "NULL";
        }
        if (value instanceof BigDecimal) {
            return ((BigDecimal) value).stripTrailingZeros().toPlainString();
        }
        return String.valueOf(value).replace("\r", " ").replace("\n", " ");
    }

    private static List<String> parseStatements(Reader reader) throws IOException {
        List<String> statements = new ArrayList<>();
        try (BufferedReader bufferedReader = new BufferedReader(reader)) {
            StringBuilder current = new StringBuilder();
            String line;
            while ((line = bufferedReader.readLine()) != null) {
                if (current.length() == 0 && line.startsWith("\uFEFF")) {
                    line = line.substring(1);
                }
                String trimmed = line.trim();
                if (trimmed.isEmpty() || trimmed.startsWith("--")) {
                    continue;
                }
                current.append(line).append('\n');
                if (trimmed.endsWith(";")) {
                    statements.add(stripTrailingSemicolon(current.toString().trim()));
                    current.setLength(0);
                }
            }
            if (current.length() > 0) {
                statements.add(stripTrailingSemicolon(current.toString().trim()));
            }
        }
        return statements;
    }

    private static String stripTrailingSemicolon(String sql) {
        if (sql.endsWith(";")) {
            return sql.substring(0, sql.length() - 1);
        }
        return sql;
    }
}
