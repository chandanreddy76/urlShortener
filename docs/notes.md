\# URL Shortener – Technical Notes



\## 1. Why Base62 instead of raw database IDs?



I used Base62 encoding to convert database IDs into shorter alphanumeric strings. Base62 uses 62 characters, including numbers, lowercase letters and uppercase letters.



For example, the database ID `1000` can be represented as `g8` using Base62.



Advantages:

\- Generates shorter URLs.

\- Maintains uniqueness because every database ID is unique.

\- Does not require random code generation.

\- Reduces the length of URLs as the database grows.



Base62 is an encoding technique, not encryption. The original ID can still be decoded.



\## 2. Why 302 instead of 301 redirection?



A 301 redirect is permanent, whereas a 302 redirect is temporary.



I used 302 because browsers may cache permanent redirects and bypass the backend on future requests.



Using 302 provides the following advantages:

\- Allows the destination URL to be changed in the future.

\- Makes it easier to implement click tracking and analytics.

\- Provides greater control over redirection.



\## 3. What happens if we run two instances of the application?



If both application instances connect to the same MySQL database, the application should work correctly because MySQL generates unique IDs for each record.



However, if both instances use separate databases or independent counters, they may generate duplicate short codes.



To support multiple instances:

\- Use a shared database.

\- Avoid storing important data in local application memory.

\- Use a load balancer to distribute incoming requests.

\- Maintain database-level uniqueness constraints.

\- Use case-sensitive comparison for Base62 codes.



This allows the application to scale horizontally while maintaining data consistency.



\## Key Learnings



Through this project, I learned:



\- Spring Boot backend development.

\- REST API development using GET and POST.

\- Entity, Repository, Service and Controller architecture.

\- Dependency injection.

\- MySQL database integration.

\- Base62 encoding.

\- Database transactions.

\- HTTP status codes and redirection.

\- Docker and application debugging.

\- Git and GitHub version control.



\## API Testing Results



| Test | Expected Result | Status |

|---|---|---|

| Shorten a URL | 200 OK with short URL | Passed |

| Access a valid short URL | 302 Found with Location header | Passed |

| Access an invalid short URL | 404 Not Found | Passed |

