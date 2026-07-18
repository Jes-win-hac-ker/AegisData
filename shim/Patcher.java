import javassist.*;
import javassist.expr.*;
import java.io.*;

public class Patcher {
    public static void main(String[] args) throws Exception {
        try {
            ClassPool pool = ClassPool.getDefault();
            pool.insertClassPath(args[0]);
            CtClass cc = pool.get("org.apache.hadoop.security.UserGroupInformation");
            
            // Add print to static initializer
            CtConstructor clinit = cc.makeClassInitializer();
            clinit.insertBefore("System.err.println(\"!!! PATCHED UserGroupInformation LOADED !!!\");");

            // Replace all calls to Subject.getSubject(context) with null
            for (CtMethod m : cc.getDeclaredMethods()) {
                m.instrument(new ExprEditor() {
                    public void edit(MethodCall mc) throws CannotCompileException {
                        if (mc.getClassName().equals("javax.security.auth.Subject") && mc.getMethodName().equals("getSubject")) {
                            mc.replace("{ $_ = null; }");
                        }
                    }
                });
            }
            
            // Also patch getLoginUser to force simple remote user (fallback)
            CtMethod m = cc.getDeclaredMethod("getLoginUser");
            m.setBody("{ return createRemoteUser(System.getProperty(\"user.name\")); }");

            cc.writeFile("shim_classes");
            System.out.println("SUCCESS: Fully patched UserGroupInformation");
        } catch (Exception e) {
            e.printStackTrace();
            System.exit(1);
        }
    }
}
