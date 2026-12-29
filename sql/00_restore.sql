-- sqlcmd -v Backup="absolute path accessible by SQL Server"
USE master;
IF DB_ID('AtlasWWI') IS NOT NULL THROW 51000,'AtlasWWI exists. Skip restore.',1;
DECLARE @root nvarchar(500)=CONVERT(nvarchar(450),SERVERPROPERTY('InstanceDefaultDataPath'))+'AtlasWWI';
DECLARE @p nvarchar(512)=@root+'.mdf', @u nvarchar(512)=@root+'_user.ndf',
 @l nvarchar(512)=@root+'.ldf', @m nvarchar(512)=@root+'_memory';
RESTORE DATABASE AtlasWWI FROM DISK=N'$(Backup)' WITH
 MOVE 'WWI_Primary' TO @p, MOVE 'WWI_UserData' TO @u,
 MOVE 'WWI_Log' TO @l, MOVE 'WWI_InMemory_Data_1' TO @m;
