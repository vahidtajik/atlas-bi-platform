USE msdb;
SET XACT_ABORT ON;
DECLARE @id uniqueidentifier,@rc int,@name sysname=N'AtlasOps daily refresh';
IF EXISTS(SELECT 1 FROM dbo.sysjobs WHERE name=@name) THROW 51010,'Job already exists',1;
BEGIN TRAN;
EXEC @rc=dbo.sp_add_job @job_name=@name,@job_id=@id OUTPUT,
 @description=N'Reload AtlasOpsDW from local WWI and process AtlasOps only.';
IF @rc<>0 THROW 51011,'Job creation failed',1;
EXEC @rc=dbo.sp_add_jobstep @job_id=@id,@step_name=N'Load warehouse',@subsystem=N'TSQL',
 @database_name=N'AtlasOpsDW',@command=N'EXEC dbo.RefreshOps;',@on_success_action=3;
IF @rc<>0 THROW 51012,'Load step failed',1;
EXEC @rc=dbo.sp_add_jobstep @job_id=@id,@step_name=N'Process model',@subsystem=N'ANALYSISCOMMAND',
 @server=N'localhost\SQL2022',
 @command=N'{"refresh":{"type":"full","objects":[{"database":"AtlasOps"}]}}';
IF @rc<>0 THROW 51013,'Model step failed',1;
EXEC @rc=dbo.sp_add_jobschedule @job_id=@id,@name=N'AtlasOps 18:30 local',
 @freq_type=4,@freq_interval=1,@active_start_time=183000;
IF @rc<>0 THROW 51014,'Schedule failed',1;
EXEC @rc=dbo.sp_add_jobserver @job_id=@id;
IF @rc<>0 THROW 51015,'Job binding failed',1;
COMMIT;
GO
EXEC dbo.sp_start_job @job_name=N'AtlasOps daily refresh';
