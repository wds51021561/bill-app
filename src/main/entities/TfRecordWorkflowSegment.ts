import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class TfRecordWorkflowSegment {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'integer' })
    workflow_id: number

    @Column({ type: 'text' })
    name: string

    @Column({ type: 'integer', default: 0 })
    sort_order: number

    @Column({ type: 'text', default: '#1890ff' })
    color: string

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}
