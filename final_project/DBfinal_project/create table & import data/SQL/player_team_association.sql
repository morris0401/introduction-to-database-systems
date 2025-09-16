CREATE TABLE player_team_association as
select  TEAM_ID, PLAYER_ID, SEASON
from player_whole;
ALTER TABLE player_team_association
ADD PRIMARY KEY (TEAM_ID, PLAYER_ID, SEASON);

ALTER TABLE player_team_association
ADD FOREIGN KEY (PLAYER_ID) REFERENCES players(PLAYER_ID);

ALTER TABLE player_team_association
ADD FOREIGN KEY (TEAM_ID) REFERENCES teams(TEAM_ID);
