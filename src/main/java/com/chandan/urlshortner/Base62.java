package com.chandan.urlshortner;

public class Base62 {

    public static String encode(long num) {
        StringBuilder sb = new StringBuilder();

        if(num == 0) {
            sb.append('0');
        }
        while (num > 0) {
            int remainder = (int) (num % 62);
            if (remainder < 10) {
                sb.append((char) ('0' + remainder));
            } else if (remainder < 36) {
                sb.append((char) ('a' + (remainder - 10)));
            } else {
                sb.append((char) ('A' + (remainder - 36)));
            }
            num /= 62;
        }
          
        return sb.reverse().toString();
    }
    public static void main(String[] args) {
        System.out.println(encode(0));    // expect 0
        System.out.println(encode(61));   // expect Z
        System.out.println(encode(62));   // expect 10
        System.out.println(encode(125));  // expect 21
    }
}
