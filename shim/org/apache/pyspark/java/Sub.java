package org.apache.pyspark.java;
import java.util.Set;
import java.util.HashSet;
import java.security.AccessControlContext;

public class Sub {
    public static Sub getSubject(AccessControlContext acc) {
        return null; 
    }
    
    public static <T> T doAs(Sub subject, java.security.PrivilegedAction<T> action) {
        return action.run();
    }
    
    public static <T> T doAs(Sub subject, java.security.PrivilegedExceptionAction<T> action) throws Exception {
        return action.run();
    }

    public Set getPrincipals() {
        return new HashSet();
    }
    
    public Set getPublicCredentials() {
        return new HashSet();
    }
    
    public Set getPrivateCredentials() {
        return new HashSet();
    }
    
    public Set getPublicCredentials(Class<?> c) {
        return new HashSet();
    }
    
    public Set getPrivateCredentials(Class<?> c) {
        return new HashSet();
    }
}
