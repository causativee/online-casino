-- DROP TABLE IF EXISTS users;

-- CREATE TABLE users
-- (
--     user_id VARCHAR PRIMARY KEY,
--     first_name TEXT NOT NULL,
--     last_name TEXT NOT NULL,
--     dob DATE NOT NULL,
--     email TEXT NOT NULL,
--     password VARCHAR NOT NULL
    
-- );

-- INSERT INTO users(first_name, last_name, dob, password, email)
-- VALUES ("Josh","Wilson",2004-09-12,"#Abc123456","joshwilson@gmail.com");




-- DROP TABLE IF EXISTS balance

-- CREATE TABLE balance
-- (
--     user_id VARCHAR FOREIGN KEY,
--     amount FLOAT NOT NULL

-- );


DROP TABLE IF EXISTS users;

CREATE TABLE users
(
    user_id VARCHAR(255) PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    dob DATE NOT NULL,
    email TEXT NOT NULL,
    password VARCHAR(255) NOT NULL
);

DROP TABLE IF EXISTS balance;

CREATE TABLE balance
(
    user_id VARCHAR(255),
    amount FLOAT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);







