import java.lang.instrument.ClassFileTransformer;
import java.lang.instrument.Instrumentation;
import java.security.ProtectionDomain;

public class SparkAgent {
    public static void premain(String agentArgs, Instrumentation inst) {
        inst.addTransformer(new ClassFileTransformer() {
            @Override
            public byte[] transform(ClassLoader loader, String className, Class<?> classBeingRedefined,
                                  ProtectionDomain protectionDomain, byte[] classfileBuffer) {
                // Aggressively patch any Hadoop or Spark class that might be using Subject
                if (className != null && (className.startsWith("org/apache/hadoop/") || className.startsWith("org/apache/spark/"))) {
                    return patch(classfileBuffer, className);
                }
                return null;
            }
        });
    }
    
    private static byte[] patch(byte[] bytes, String className) {
        byte[] target = "javax/security/auth/Subject".getBytes();
        byte[] replacement = "org/apache/pyspark/java/Sub".getBytes();
        boolean matched = false;
        byte[] result = bytes.clone();
        for (int i = 0; i < result.length - target.length; i++) {
            boolean match = true;
            for (int j = 0; j < target.length; j++) {
                if (result[i + j] != target[j]) {
                    match = false;
                    break;
                }
            }
            if (match) {
                for (int j = 0; j < target.length; j++) {
                    result[i + j] = replacement[j];
                }
                matched = true;
            }
        }
        if (matched) {
            // System.err.println("[SparkAgent] Patched " + className);
        }
        return matched ? result : null;
    }
}
