USE lfms;
-- SAMPLE DATA ONLY. Replace locations with the official UP Mindanao list.

INSERT INTO category (category_name) VALUES
('Gadgets'),('IDs & Cards'),('Clothing'),('Accessories'),('Bags'),('Books & Stationery'),('Keys'),('Wallets'),('Umbrellas'),('Others');

INSERT INTO location (location_name, building_or_zone) VALUES
('Library','Academic Zone'),
('Administration Building','Admin Zone'),
('Canteen','Common Areas'),
('Gymnasium','Sports Zone'),
('Lecture Hall 1','Academic Zone');

INSERT INTO storage_location (office_name, contact_info) VALUES
('Security Office','local 101'),
('Office of Student Affairs','local 102');

-- DEV ONLY test accounts. All use the password: LfmsTest123
INSERT INTO app_user (first_name,last_name,email,password_hash,role) VALUES
('Ana','Admin','admin.test@up.edu.ph','pbkdf2:sha256:1000000$3uGsjSTgujnhJYHB$9f527e17d070ff72533cfe94a1ad00fb3b6dc83a0248ee14e6d83bcba57081a5','admin'),
('Juan','Dela Cruz','juan.test@up.edu.ph','pbkdf2:sha256:1000000$efSOyZeGUkRnCvRH$2c8911fd766f563a64c2d27df850276cd8c70ddd43200a7a95e8860917f92b5d','student'),
('Maria','Santos','maria.test@up.edu.ph','pbkdf2:sha256:1000000$iyuXwoaXGdm9Y1M9$2c66c53934db3ef2070bb56be58c30eeeabd0f4d415baee1a08640bd71f04884','student'),
('Pedro','Reyes','pedro.test@up.edu.ph','pbkdf2:sha256:1000000$mNDRSyBJrJEElEcz$a678899a6f2edb2c2394bd74cae7ddaa559beecb3ec24afe8cd884c68e95d188','faculty'),
('Sam','Staff','staff.test@up.edu.ph','pbkdf2:sha256:1000000$tySGYPocWc0Z5foo$2c289b7298b3e39051edb438902a330ae0546c83f252c554df41ddfec02d4ec5','staff'),
('Pia','Personnel','personnel.test@up.edu.ph','pbkdf2:sha256:1000000$SUfIhIgJwVto0jPl$8d5d9ef51a3b3bf3418c2d9e9095499b16871aec3d119d5b080a8c2e82a89f9c','personnel');

-- Lost: black umbrella near library (the proposal's example)
INSERT INTO lost_report (user_id,category_id,location_id,item_name,description,distinguishing_features,color,brand,date_lost)
VALUES (2,9,1,'Black umbrella','Foldable umbrella','Initials JD on the handle','Black','Fulton','2026-11-10 14:00:00'),
       (3,1,3,'Phone','Smartphone with cracked corner','Anime sticker on case','Blue','Samsung','2026-11-09 12:30:00');

-- Found: matches the umbrella (should score high), plus an unrelated item
INSERT INTO found_report (finder_user_id,category_id,location_id,storage_id,description,color,brand,date_found,status)
VALUES (4,9,1,1,'Foldable umbrella, initials on handle','Black','Fulton','2026-11-11 09:00:00','Stored'),
       (4,7,4,2,'Set of keys with red lanyard','Silver',NULL,'2026-11-11 16:00:00','Stored');

INSERT INTO verification_question (found_id,question_text) VALUES
(1,'What initials are on the handle?'),
(1,'What brand is the umbrella?');
